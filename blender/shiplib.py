"""shiplib — 長渡號共用建模工具庫 (Blender 4.5 / numpy)。
用法見 docs/BUILD_GUIDE.md。所有幾何都累積在 Builder 裡，最後用 S.add / S.inst 變成可點選物件。
"""
import bpy, json, math, os, struct
import numpy as np
from contextlib import contextmanager

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
PUB = os.path.join(ROOT, 'web', 'public')
MATS = json.load(open(os.path.join(PUB, 'materials.json'), encoding='utf8'))
CUT = (-110., 10.)          # 剖面切口角度
_BASE = set(MATS)
KEEP = (10., 250.)          # 留下的部分
SPINE_R = 3.4
TAU = math.tau
rad = math.radians


# ------------------------------------------------------------------ 矩陣
def T(x=0, y=0, z=0):
    if hasattr(x, '__len__'): x, y, z = x
    m = np.eye(4); m[:3, 3] = (x, y, z); return m


def Sc(x, y=None, z=None):
    if y is None: y = z = x
    return np.diag([x, y, z, 1.])


def R(axis, deg):
    """繞 'x'/'y'/'z' 或任意向量旋轉"""
    if isinstance(axis, str): axis = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[axis]
    a = np.asarray(axis, float); a = a / np.linalg.norm(a); t = rad(deg); c, s = math.cos(t), math.sin(t)
    x, y, z = a; C = 1 - c; m = np.eye(4)
    m[:3, :3] = [[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]]
    return m


def frame(p0, p1, roll=0):
    """原點在 p0、+Z 指向 p1 的座標系"""
    p0 = np.asarray(p0, float); z = np.asarray(p1, float) - p0; L = np.linalg.norm(z); z = z / L
    up = np.array([0, 0, 1.]) if abs(z[2]) < .95 else np.array([1., 0, 0])
    x = np.cross(up, z); x /= np.linalg.norm(x); y = np.cross(z, x)
    m = np.eye(4); m[:3, 0] = x; m[:3, 1] = y; m[:3, 2] = z; m[:3, 3] = p0
    return (m @ R('z', roll) if roll else m), L


def polar(a, r, x=0, inward=False):
    """圓筒表面的局部座標系：局部 +X = 船頭方向、+Z = 朝外 (inward=True 時朝軸心，用來在筒內蓋房子)。
    a 可以是陣列 → 回傳 (N,4,4)"""
    a, r, x = np.broadcast_arrays(np.asarray(a, float), np.asarray(r, float), np.asarray(x, float))
    t = np.radians(a); s, c = np.sin(t), np.cos(t); m = np.zeros(a.shape + (4, 4)); g = -1. if inward else 1.
    m[..., 0, 0] = 1
    m[..., 1, 2] = g * s; m[..., 2, 2] = g * c        # z 軸
    m[..., 1, 1] = g * c; m[..., 2, 1] = -g * s       # y = z × x
    m[..., 0, 3] = x; m[..., 1, 3] = r * s; m[..., 2, 3] = r * c; m[..., 3, 3] = 1
    return m


def xf(pos, rotz=0, scale=1):
    """批次產生 (N,4,4)：pos (N,3)、rotz 度 (N,) 、scale (N,) 或 (N,3)。給 S.inst 用"""
    pos = np.atleast_2d(np.asarray(pos, float)); n = len(pos); t = np.radians(np.broadcast_to(rotz, n)); s = np.asarray(scale, float)
    s = np.broadcast_to(s[:, None] if s.ndim == 1 and len(s) == n and n != 3 else s, (n, 3))
    m = np.zeros((n, 4, 4)); c, q = np.cos(t), np.sin(t)
    m[:, 0, 0] = c * s[:, 0]; m[:, 1, 0] = q * s[:, 0]; m[:, 0, 1] = -q * s[:, 1]; m[:, 1, 1] = c * s[:, 1]; m[:, 2, 2] = s[:, 2]; m[:, :3, 3] = pos; m[:, 3, 3] = 1
    return m


# ------------------------------------------------------------------ Builder
class Builder:
    """累積幾何。每個 prim 都吃 mat=材質名；座標會套用目前的 at() 變換堆疊。"""

    def __init__(self): self.V = []; self.F = []; self.n = 0; self.M = np.eye(4); self.names = []

    @contextmanager
    def at(self, *mats):
        old = self.M
        for m in mats: self.M = self.M @ m
        try: yield self
        finally: self.M = old

    def mesh(self, V, F, mat='hull_grey', smooth=False):
        """V (n,3)；F：同邊數的 (m,k) 陣列，或多個此種陣列的 list"""
        if mat not in MATS: raise KeyError(f'沒有材質 {mat}')
        V = np.asarray(V, float)
        if len(V) == 0: return
        W = V @ self.M[:3, :3].T + self.M[:3, 3]
        flip = np.linalg.det(self.M[:3, :3]) < 0
        if mat not in self.names: self.names.append(mat)
        mi = self.names.index(mat)
        for f in (F if isinstance(F, list) else [F]):
            f = np.asarray(f, int)
            if f.size == 0: continue
            if flip: f = f[:, ::-1]
            self.F.append((f + self.n, mi, smooth))
        self.V.append(W); self.n += len(W)

    def merge(self, other, *mats):
        """把另一個 Builder 複製進來 (可多次，做重複件)"""
        m = self.M
        for q in mats: m = m @ q
        V = np.concatenate(other.V) @ m[:3, :3].T + m[:3, 3]; flip = np.linalg.det(m[:3, :3]) < 0
        for f, mi, s in other.F:
            nm = other.names[mi]
            if nm not in self.names: self.names.append(nm)
            self.F.append(((f[:, ::-1] if flip else f) + self.n, self.names.index(nm), s))
        self.V.append(V); self.n += len(V)

    # ---- 方塊
    def box(self, size, loc=(0, 0, 0), mat='hull_grey', bevel=0., base=False):
        """base=True → loc 是底面中心。bevel = 倒角尺寸 (單位)"""
        sx, sy, sz = [s / 2 for s in size]; lx, ly, lz = loc
        if base: lz += sz
        b = min(bevel, sx * .9, sy * .9, sz * .9)
        if b <= 0:
            V = np.array([[x, y, z] for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]) + (lx, ly, lz)
            F = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
            return self.mesh(V, np.array(F), mat)
        V = []; idx = {}
        for i, X in enumerate((-1, 1)):
            for j, Y in enumerate((-1, 1)):
                for k, Z in enumerate((-1, 1)):
                    for ax in range(3):
                        p = [X * (sx - b), Y * (sy - b), Z * (sz - b)]; p[ax] = (X * sx, Y * sy, Z * sz)[ax]
                        idx[i, j, k, ax] = len(V); V.append(p)
        Q = []; Tn = []; q = idx
        Q += [[q[0, 0, 0, 0], q[0, 0, 1, 0], q[0, 1, 1, 0], q[0, 1, 0, 0]], [q[1, 0, 0, 0], q[1, 1, 0, 0], q[1, 1, 1, 0], q[1, 0, 1, 0]],
              [q[0, 0, 0, 1], q[1, 0, 0, 1], q[1, 0, 1, 1], q[0, 0, 1, 1]], [q[0, 1, 0, 1], q[0, 1, 1, 1], q[1, 1, 1, 1], q[1, 1, 0, 1]],
              [q[0, 0, 0, 2], q[0, 1, 0, 2], q[1, 1, 0, 2], q[1, 0, 0, 2]], [q[0, 0, 1, 2], q[1, 0, 1, 2], q[1, 1, 1, 2], q[0, 1, 1, 2]]]
        V = np.array(V)
        def quad(a, b_, c, d):
            n = np.cross(V[b_] - V[a], V[c] - V[a]); ctr = V[[a, b_, c, d]].mean(0)
            return [a, b_, c, d] if n @ ctr > 0 else [d, c, b_, a]
        for u in (0, 1):
            for v in (0, 1):
                Q.append(quad(q[0, u, v, 1], q[1, u, v, 1], q[1, u, v, 2], q[0, u, v, 2]))
                Q.append(quad(q[u, 0, v, 0], q[u, 1, v, 0], q[u, 1, v, 2], q[u, 0, v, 2]))
                Q.append(quad(q[u, v, 0, 0], q[u, v, 1, 0], q[u, v, 1, 1], q[u, v, 0, 1]))
        for i in (0, 1):
            for j in (0, 1):
                for k in (0, 1):
                    a, b_, c = q[i, j, k, 0], q[i, j, k, 1], q[i, j, k, 2]
                    n = np.cross(V[b_] - V[a], V[c] - V[a]); Tn.append([a, b_, c] if n @ V[a] > 0 else [a, c, b_])
        self.mesh(V + (lx, ly, lz), [np.array(Q), np.array(Tn)], mat)

    def boxes(self, mats, size=(1, 1, 1), mat='hull_grey', base=True):
        """大量無倒角方塊：mats (N,4,4)，size (3,) 或 (N,3)。向量化，幾萬個也快"""
        mats = np.asarray(mats, float); n = len(mats)
        if n == 0: return
        sz = np.broadcast_to(np.asarray(size, float), (n, 3))
        C = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in ((0, 1) if base else (-.5, .5))])
        P = C[None] * sz[:, None]; W = np.einsum('nij,nkj->nki', mats[:, :3, :3], P) + mats[:, None, :3, 3]
        F = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
        self.mesh(W.reshape(-1, 3), (F[None] + np.arange(n)[:, None, None] * 8).reshape(-1, 4), mat)

    # ---- 旋轉體 (全部繞局部 X 軸；要別的軸就用 at(R(...)))
    def lathe(self, prof, a=(0, 360), seg=64, mat='hull_grey', closed=False, caps=True, smooth=True, sharp=30):
        """prof [(x,r),...] 繞 X 旋轉。closed=True 代表輪廓是封閉截面 (有厚度的殼)，切面會自動封口。
        輪廓方向：沿 +X 前進時外表面朝外；封閉截面用「外側由 -X 往 +X，再由內側繞回」。"""
        P = np.asarray(prof, float); n = len(P); full = abs(a[1] - a[0]) >= 359.99
        seg = max(3, int(round(seg * abs(a[1] - a[0]) / 360))) if not full else seg
        # 尖角處拆點，讓平滑著色不會糊掉
        E = np.diff(np.vstack([P, P[:1]]) if closed else P, axis=0); ne = len(E)
        if smooth and sharp is not None:
            ang = np.arctan2(E[:, 1], E[:, 0]); strips = []; cur = [0]
            for i in range(1, ne):
                d = abs((ang[i] - ang[i - 1] + math.pi) % TAU - math.pi)
                if d > rad(sharp): strips.append(cur); cur = [i]
                else: cur.append(i)
            strips.append(cur)
        else: strips = [[i] for i in range(ne)]
        t = np.radians(np.linspace(a[0], a[1], seg + 1)); s, c = np.sin(t), np.cos(t)
        for st in strips:
            ids = [i for i in st] + [st[-1] + 1]; Q = P[[i % n for i in ids]]; k = len(Q)
            V = np.stack([np.repeat(Q[None, :, 0], seg + 1, 0), Q[None, :, 1] * s[:, None], Q[None, :, 1] * c[:, None]], -1).reshape(-1, 3)
            i, j = np.meshgrid(np.arange(seg), np.arange(k - 1), indexing='ij'); o = (i * k + j).ravel()
            self.mesh(V, np.stack([o, o + 1, o + k + 1, o + k], 1), mat, smooth)
        if closed and caps and not full:
            tri = _earclip(P)
            for q, tt in enumerate((t[0], t[-1])):
                V = np.stack([P[:, 0], P[:, 1] * math.sin(tt), P[:, 1] * math.cos(tt)], 1)
                self.mesh(V, tri if q == 0 else tri[:, ::-1], mat)

    def shell(self, prof, t, a=(0, 360), seg=64, mat='hull_grey', inner=None):
        """把開放輪廓往軸心加厚 t 成殼 (切面有厚度)。inner=內面材質 (預設同 mat)"""
        P = np.asarray(prof, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
        Q = P + np.stack([d[:, 1], -d[:, 0]], 1) * t; Q[:, 1] = np.maximum(Q[:, 1], 0)
        if inner is None or inner == mat: return self.lathe(np.vstack([P, Q[::-1]]), a, seg, mat, closed=True)
        self.lathe(P, a, seg, mat); self.lathe(Q[::-1], a, seg, inner)
        for i, j in ((0, 0), (-1, -1)):
            e = [Q[i], P[j]] if i == 0 else [P[j], Q[i]]
            self.lathe(e, a, seg, mat)
        if abs(a[1] - a[0]) < 359.99:
            n = len(P)
            for q, deg in enumerate(a):
                tt = rad(deg); A = np.vstack([P, Q]); V = np.stack([A[:, 0], A[:, 1] * math.sin(tt), A[:, 1] * math.cos(tt)], 1)
                k = np.arange(n - 1); f = np.stack([k, k + n, k + n + 1, k + 1], 1); self.mesh(V, f if q == 0 else f[:, ::-1], mat)

    def tube(self, ro, ri, x0, x1, a=(0, 360), seg=64, mat='hull_grey', bevel=0.):
        """空心圓筒 (可只做一段弧)。ri=0 就是實心圓柱"""
        b = min(bevel, (ro - ri) * .45, abs(x1 - x0) * .45)
        P = [(x0, ro - b), (x0 + b, ro), (x1 - b, ro), (x1, ro - b)] if b > 0 else [(x0, ro), (x1, ro)]
        P += [(x1, ri), (x0, ri)]
        self.lathe(P, a, seg, mat, closed=True)

    def cyl(self, r, x0, x1, seg=24, mat='hull_grey', bevel=0., r2=None):
        """沿局部 X 的實心圓柱/圓錐 (r2 = x1 端半徑)"""
        r2 = r if r2 is None else r2; b = min(bevel, r * .5, abs(x1 - x0) * .4)
        P = [(x0, 0), (x0, r - b), (x0 + b, r), (x1 - b, r2), (x1, r2 - b), (x1, 0)] if b > 0 else [(x0, 0), (x0, r), (x1, r2), (x1, 0)]
        self.lathe(P, (0, 360), seg, mat)

    def rod(self, p0, p1, r, seg=8, mat='frame', r2=None, caps=True):
        """任意兩點間的圓桿"""
        m, L = frame(p0, p1)
        with self.at(m, R('y', -90)): self.cyl(r, 0, L, seg, mat, r2=r2) if caps else self.lathe([(0, r), (L, r if r2 is None else r2)], seg=seg, mat=mat)

    def beam(self, p0, p1, w, h=None, mat='frame', bevel=0.):
        """任意兩點間的方樑"""
        m, L = frame(p0, p1)
        with self.at(m): self.box((w, h or w, L), (0, 0, L / 2), mat, bevel)

    def sphere(self, r, loc=(0, 0, 0), seg=48, mat='hull_grey', a=(0, 360), t=0., squash=1.):
        """球；a 給範圍就做切開的球殼 (t=殼厚)"""
        k = max(8, seg // 2); f = np.linspace(0, math.pi, k + 1); P = np.stack([-np.cos(f) * r * squash, np.sin(f) * r], 1); P[0, 1] = P[-1, 1] = 0
        with self.at(T(*loc)):
            if t > 0: Q = np.stack([-np.cos(f) * (r - t) * squash, np.sin(f) * (r - t)], 1); self.lathe(np.vstack([P, Q[::-1]]), a, seg, mat, closed=True)
            else: self.lathe(P, a, seg, mat)

    def torus(self, Rr, r, x=0, a=(0, 360), seg=96, tube=16, mat='steel'):
        """環 (環軸 = X)；Rr 大半徑、r 管半徑"""
        f = np.linspace(0, -TAU, tube + 1)[:-1]; self.lathe(np.stack([x + np.cos(f) * r, Rr + np.sin(f) * r], 1), a, seg, mat, closed=True, sharp=80)

    def pipe(self, pts, r, seg=8, mat='steel', closed=False, bend=0., bn=5):
        """沿折線掃管；bend>0 → 轉角圓弧半徑"""
        P = np.asarray(pts, float)
        if bend > 0 and len(P) > 2:
            out = [P[0]]
            for i in range(1, len(P) - 1):
                a, b, c = P[i - 1], P[i], P[i + 1]; u = a - b; v = c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); d = min(bend, lu * .49, lv * .49)
                p, q = b + u / lu * d, b + v / lv * d
                for t in np.linspace(0, 1, bn + 1): out.append((1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q)
            out.append(P[-1]); P = np.array(out)
        n = len(P); d = np.gradient(P, axis=0) if not closed else np.roll(P, -1, 0) - np.roll(P, 1, 0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-12
        up = np.array([0, 0, 1.]) if abs(d[0][2]) < .9 else np.array([1., 0, 0]); x = np.cross(up, d[0]); x /= np.linalg.norm(x); Vs = []; f = np.linspace(0, TAU, seg + 1)[:-1]
        for i in range(n):
            x = x - d[i] * (x @ d[i]); x /= np.linalg.norm(x) + 1e-12; y = np.cross(d[i], x); Vs.append(P[i] + r * (np.cos(f)[:, None] * x + np.sin(f)[:, None] * y))
        V = np.concatenate(Vs); m = n if closed else n - 1; i, j = np.meshgrid(np.arange(m), np.arange(seg), indexing='ij'); i, j = i.ravel(), j.ravel(); i2 = (i + 1) % n; j2 = (j + 1) % seg
        self.mesh(V, np.stack([i * seg + j, i * seg + j2, i2 * seg + j2, i2 * seg + j], 1), mat, True)
        if not closed:
            self.mesh(Vs[0], np.arange(seg)[None, ::-1], mat); self.mesh(Vs[-1], np.arange(seg)[None], mat)

    def prism(self, poly, h, mat='hull_grey', bevel=0., z=0.):
        """XY 平面多邊形 (逆時針) 往 +Z 拉高 h。bevel = 頂面內縮倒角"""
        P = np.asarray(poly, float); n = len(P)
        if np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]) < 0: P = P[::-1]
        layers = [(P, z), (P, z + h - bevel)]
        if bevel > 0:
            c = P.mean(0); e = np.roll(P, -1, 0) - P; e /= np.linalg.norm(e, axis=1, keepdims=True); nr = np.stack([-e[:, 1], e[:, 0]], 1); mi = nr + np.roll(nr, 1, 0); mi /= np.maximum(np.einsum('ij,ij->i', mi, nr)[:, None], .3); layers.append((P + mi * bevel, z + h))
        for (A, z0), (B, z1) in zip(layers, layers[1:]):
            V = np.vstack([np.c_[A, np.full(n, z0)], np.c_[B, np.full(n, z1)]]); i = np.arange(n); j = (i + 1) % n; self.mesh(V, np.stack([i, j, j + n, i + n], 1), mat)
        tr = _earclip(P); A, z1 = layers[-1]
        self.mesh(np.c_[A, np.full(n, z1)], tr[:, ::-1] if _ccw(P, tr) < 0 else tr, mat); self.mesh(np.c_[P, np.full(n, z)], tr if _ccw(P, tr) < 0 else tr[:, ::-1], mat)

    # ---- 結構件
    def truss(self, p0, p1, w, bays=None, r=None, mat='frame', sides=4, seg=6, diag=True, roll=0):
        """桁架：sides 根主桿 + 橫桿 + 斜撐。w=邊寬，r=主桿半徑"""
        m, L = frame(p0, p1, roll); bays = bays or max(1, int(round(L / w))); r = r or w * .06; rr = w / 2 * (math.sqrt(2) if sides == 4 else 1.1547)
        c = [(rr * math.cos(TAU * (i + .5) / sides), rr * math.sin(TAU * (i + .5) / sides)) for i in range(sides)]
        with self.at(m):
            for x, y in c: self.rod((x, y, 0), (x, y, L), r, seg, mat)
            for k in range(bays + 1):
                z = L * k / bays
                for i in range(sides):
                    a, b = c[i], c[(i + 1) % sides]; self.rod((*a, z), (*b, z), r * .6, 5, mat, caps=False)
                    if diag and k < bays: q = L * (k + 1) / bays; s, e = (a, b) if (k + i) % 2 else (b, a); self.rod((*s, z), (*e, q), r * .5, 5, mat, caps=False)

    def ring_frame(self, r, w, h, x=0, a=(0, 360), seg=96, mat='frame', holes=0):
        """環肋 (工字截面)：外半徑 r、沿軸寬 w、徑向高 h"""
        t = w * .22; f = h * .18
        self.tube(r, r - f, x - w / 2, x + w / 2, a, seg, mat); self.tube(r - h + f, r - h, x - w / 2, x + w / 2, a, seg, mat); self.tube(r - f, r - h + f, x - t / 2, x + t / 2, a, seg, mat)
        if holes:
            aa = np.linspace(a[0], a[1], holes + 1)[:-1] + (a[1] - a[0]) / holes / 2; self.boxes(polar(aa, r - h + f, x), (w * .8, t, h - 2 * f), mat)

    def panels(self, r, x0, x1, a=(0, 360), nx=8, na=24, gap=.06, t=.12, jitter=.6, mats=('hull_white',), skip=0., seed=0, inward=False, bevel=.03):
        """在圓筒面上鋪一片片微微凸起的裝甲板。r=底面半徑，t=板厚。mats 會隨機挑 (可重複列出加權)"""
        rng = np.random.default_rng(seed); dx = (x1 - x0) / nx; da = (a[1] - a[0]) / na; sg = -1 if inward else 1; sub = max(1, int(math.ceil(da / 6)))
        for i in range(nx):
            for j in range(na):
                if rng.random() < skip: continue
                h = t * (1 + jitter * (rng.random() - .5) * 2); m = mats[rng.integers(len(mats))]; ga = math.degrees(gap / r) / 2; A = (a[0] + j * da + ga, a[0] + (j + 1) * da - ga); X0, X1 = x0 + i * dx + gap / 2, x0 + (i + 1) * dx - gap / 2
                aa = np.radians(np.linspace(A[0], A[1], sub + 1)); bv = min(bevel, h * .5); ba = bv / r; am = aa.copy(); am[0] += ba; am[-1] -= ba
                V = []; k = sub + 1
                for (an, rr, xa, xb) in ((aa, r, X0, X1), (aa, r + sg * (h - bv), X0, X1), (am, r + sg * h, X0 + bv, X1 - bv)):
                    for xx in (xa, xb): V.append(np.stack([np.full(k, xx), rr * np.sin(an), rr * np.cos(an)], 1))
                V = np.concatenate(V); F = []; q = np.arange(sub)
                F.append(np.stack([4 * k + q, 5 * k + q, 5 * k + q + 1, 4 * k + q + 1], 1))
                for l in (0, 1):
                    b0, b1 = l * 2 * k, (l + 1) * 2 * k
                    F.append(np.stack([b0 + q, b1 + q, b1 + q + 1, b0 + q + 1], 1)); F.append(np.stack([b0 + k + q, b0 + k + q + 1, b1 + k + q + 1, b1 + k + q], 1))
                    F.append(np.array([[b0, b0 + k, b1 + k, b1]])); F.append(np.array([[b0 + sub, b1 + sub, b1 + k + sub, b0 + k + sub]]))
                F = np.concatenate(F); self.mesh(V, F[:, ::-1] if inward else F, m)

    def greeble(self, r, x0, x1, a=(0, 360), n=200, size=(.2, 1.2), h=(.05, .4), mats=('tech', 'tech_dark', 'frame'), seed=0, inward=False):
        """圓筒面上的機電小方塊。n=數量"""
        rng = np.random.default_rng(seed); M = polar(rng.uniform(a[0], a[1], n), r, rng.uniform(x0, x1, n), inward)
        s = np.exp(rng.uniform(math.log(size[0]), math.log(size[1]), (n, 2))); hh = rng.uniform(h[0], h[1], n); k = rng.integers(len(mats), size=n); S_ = np.c_[s, hh]
        for i, m in enumerate(mats): self.boxes(M[k == i], S_[k == i], m)

    def greeble_plane(self, sx, sy, n=200, size=(.2, 1.2), h=(.05, .4), mats=('tech', 'tech_dark', 'frame'), seed=0):
        """局部 XY 平面 (中心在原點) 上的機電小方塊，往 +Z 長"""
        rng = np.random.default_rng(seed); s = np.exp(rng.uniform(math.log(size[0]), math.log(size[1]), (n, 2))); p = np.c_[rng.uniform(-.5, .5, n) * np.maximum(sx - s[:, 0], .01), rng.uniform(-.5, .5, n) * np.maximum(sy - s[:, 1], .01), np.zeros(n)]
        S_ = np.c_[s, rng.uniform(h[0], h[1], n)]; k = rng.integers(len(mats), size=n); M = xf(p)
        for i, m in enumerate(mats): self.boxes(M[k == i], S_[k == i], m)

    def dish(self, r, depth, mat='hull_white', back='frame', seg=48, feed=True):
        """拋物面天線，開口朝局部 +X，底在原點"""
        q = np.linspace(0, 1, 13); P = np.stack([depth * q ** 2, r * q], 1); self.lathe(P[::-1], seg=seg, mat=mat); self.lathe(P - (.02 * r, 0), seg=seg, mat=back)
        self.torus(r, .015 * r, depth, seg=seg, tube=6, mat=back)
        for i in range(12):
            with self.at(R('x', i * 30)): self.pipe([(depth * t * t - .05 * r, 0, r * t) for t in np.linspace(.08, .98, 8)], .012 * r, 5, back)
        self.torus(r * .55, .012 * r, depth * .3 - .06 * r, seg=seg, tube=5, mat=back)
        if feed:
            f = r * .8
            for i in range(3):
                with self.at(R('x', i * 120)): self.rod((depth, 0, r * .97), (f, 0, r * .05), .012 * r, 5, back)
            self.cyl(.08 * r, f - .05 * r, f + .12 * r, 12, 'tech_dark', .01 * r)

    def stairs(self, w, run, rise, n, mat='concrete'):
        """沿 +Y 上升的樓梯 (特寫用)"""
        for i in range(n): self.box((w, run, rise * (i + 1)), (0, run * (i + .5), rise * (i + 1) / 2), mat)

    def railing(self, pts, h=1.05, step=1.2, mat='steel', r=.025):
        """沿折線的欄杆 (特寫用，公尺)"""
        P = np.asarray(pts, float)
        for hh in (h, h * .55): self.pipe(P + (0, 0, hh), r, 6, mat)
        for a, b in zip(P, P[1:]):
            n = max(1, int(np.linalg.norm(b - a) / step))
            for i in range(n + 1): p = a + (b - a) * i / n; self.rod(p, p + (0, 0, h), r * .9, 5, mat)


def _ccw(P, tr):
    a, b, c = P[tr[0]]; return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _earclip(P):
    """簡單多邊形三角化；回傳方向讓 (x,r) 平面在 a 起始面朝 -切線方向"""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    t = np.array(tessellate_polygon([[Vector((p[0], p[1], 0)) for p in P]]), int)
    a, b, c = P[t[:, 0]], P[t[:, 1]], P[t[:, 2]]; s = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    t[s < 0] = t[s < 0][:, ::-1]
    return t


# ------------------------------------------------------------------ 場景
class _State: pass
ST = _State()


def reset(code):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ST.code = code; ST.objs = []; ST.inst = []; ST.anchors = {}; ST.lights = []; ST.views = []; ST.detail = code[0] in 'DEFRP'
    ST.col = bpy.data.collections.new('ship'); bpy.context.scene.collection.children.link(ST.col)


def _hex(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c]


def material(name):
    m = bpy.data.materials.get(name)
    if m: return m
    d = MATS[name]; m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; P = nt.nodes['Principled BSDF']; L = nt.links
    col = _hex(d['color']); P.inputs['Base Color'].default_value = (*col, 1); P.inputs['Roughness'].default_value = min(1, d['rough']); P.inputs['Metallic'].default_value = d['metal']
    def img(kind, nc):
        p = os.path.join(PUB, 'tex', f"{d['tex']}_{kind}.jpg")
        if not os.path.exists(p): return None
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(p, check_existing=True); n.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; return n
    if d['tex']:
        c = img('c', False); mx = nt.nodes.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; b = d.get('boost', 1); mx.inputs[1].default_value = [v * b for v in col]; L.new(c.outputs[0], mx.inputs[0]); L.new(mx.outputs[0], P.inputs['Base Color'])
        r = img('r', True); mr = nt.nodes.new('ShaderNodeMath'); mr.operation = 'MULTIPLY'; mr.inputs[1].default_value = d['rough']; mr.use_clamp = True; L.new(r.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], P.inputs['Roughness'])
        n = img('n', True); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = .8; L.new(n.outputs[0], nm.inputs[1]); L.new(nm.outputs[0], P.inputs['Normal'])
    if d.get('emissive'):
        ec = _hex(d['emissive']); P.inputs['Emission Color'].default_value = (*ec, 1); P.inputs['Emission Strength'].default_value = d['estr'] * .6; e = img('e', False) if d['tex'] else None
        if e:
            mx = nt.nodes.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = ec; L.new(e.outputs[0], mx.inputs[0]); L.new(mx.outputs[0], P.inputs['Emission Color'])
    if d.get('opacity', 1) < 1: P.inputs['Alpha'].default_value = d['opacity']; m.surface_render_method = 'BLENDED'
    return m


def _mesh(b, name):
    V = np.concatenate(b.V); me = bpy.data.meshes.new(name); loops = []; starts = []; mi = []; sm = []; k = 0
    for f, m, s in b.F:
        n, w = f.shape; loops.append(f.ravel()); starts.append(k + np.arange(n) * w); k += n * w; mi.append(np.full(n, m)); sm.append(np.full(n, s))
    loops = np.concatenate(loops); starts = np.concatenate(starts); mi = np.concatenate(mi); sm = np.concatenate(sm)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index', loops.astype(np.int32)); me.polygons.add(len(starts)); me.polygons.foreach_set('loop_start', starts.astype(np.int32))
    me.polygons.foreach_set('material_index', mi.astype(np.int32)); me.polygons.foreach_set('use_smooth', sm)
    for nm in b.names: me.materials.append(material(nm))
    me.update(calc_edges=True); me.validate()
    # 世界尺度 box-projection UV
    n = len(me.polygons); nr = np.zeros(n * 3, np.float32); me.polygons.foreach_get('normal', nr); nr = np.abs(nr.reshape(-1, 3)); ls = np.zeros(n, np.int32); lt = np.zeros(n, np.int32); me.polygons.foreach_get('loop_start', ls); me.polygons.foreach_get('loop_total', lt)
    pm = np.zeros(n, np.int32); me.polygons.foreach_get('material_index', pm); vi = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[vi]
    ax = np.repeat(np.argmax(nr * (1.02, 1, 1.01), 1), lt); tl = np.repeat(np.array([np.broadcast_to(MATS[x]['tile'], 2) for x in b.names], np.float32)[pm], lt, 0); of = np.repeat(np.array([MATS[x].get('off', (0, 0)) for x in b.names], np.float32)[pm], lt, 0)
    if b.names and len(ax) == len(co):
        uM = getattr(b, 'uv_M', None)                     # 旋轉過的圓環：先轉回自己的座標再展開
        if uM is not None: q = np.linalg.inv(uM); co = (co @ q[:3, :3].T + q[:3, 3]).astype(np.float32)
        rr = np.repeat(np.array([bool(getattr(b, 'cyl_uv', False))] * n), lt); u = np.where(ax == 0, co[:, 1], co[:, 0]); v = np.where(ax == 2, co[:, 1], co[:, 2])
        if rr.any(): # 圓筒展開 UV：u=x, v=弧長
            cc = getattr(b, 'cyl_c', None); oy = oz = 0.      # cyl_c=[(頂點數上限, y, z)]：同一物件裡多個筒各自的軸心
            if cc: k = np.searchsorted([q[0] for q in cc], vi, side='right'); k = np.minimum(k, len(cc) - 1); oy = np.array([q[1] for q in cc])[k]; oz = np.array([q[2] for q in cc])[k]
            an = np.arctan2(co[:, 1] - oy, co[:, 2] - oz); first = np.repeat(an[ls], lt); an = first + (an - first + math.pi) % TAU - math.pi; radr = getattr(b, 'cyl_uv'); u, v = (an * radr, co[:, 0]) if uM is not None else (co[:, 0], an * radr)
        sc = getattr(b, 'sph_uv', None)
        if sc is not None: # 球面經緯 UV：sc = 球心，軸朝 z
            sl = getattr(b, 'sph_c', None); c0 = np.array(sc, np.float32)[:3]
            if sl: k = np.minimum(np.searchsorted([q[0] for q in sl], vi, side='right'), len(sl) - 1); c0 = np.array([q[1] for q in sl], np.float32)[k]
            q = co - c0; an = np.arctan2(q[:, 1], q[:, 0]); first = np.repeat(an[ls], lt); an = first + (an - first + math.pi) % TAU - math.pi; u = an / TAU; v = .5 + np.arcsin(np.clip(q[:, 2] / np.maximum(1e-6, np.linalg.norm(q, axis=1)), -1, 1)) / math.pi
        uv = np.stack([u, v], 1) / tl + of; me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.astype(np.float32).ravel())
    return me


def add(b, name, part, ex=None, t=(0, 1), cut=False, spin=0, ext=False, keep=False):
    """Builder → 可點選物件。
    part  零件 id (對應 JSON 的 parts)，同 part 可以有多個物件
    ex    拆解位移向量 (單位)，t=(開始,結束) 為拆解滑桿 0..1 中的移動區間 (外層先動)
    cut   True = 剖面模式會隱藏
    spin  +1/-1 = 隨艙筒自轉
    ext   True = 全船遠看時也要顯示 (放進輕量外觀檔)
    keep  保留供內部使用"""
    if not b.V: print('  ! 空物件', name); return None
    o = bpy.data.objects.new(name, _mesh(b, name)); ST.col.objects.link(o); _tag(o, part, ex, t, cut, spin, ext); ST.objs.append(o); return o


def _tag(o, part, ex, t, cut, spin, ext):
    o['part'] = part; o['ext'] = int(ext)
    if ex is not None: o['ex'] = [float(v) for v in ex]; o['t0'] = float(t[0]); o['t1'] = float(t[1])
    if cut: o['cut'] = 1
    if spin: o['spin'] = float(spin)


def inst(proto, mats, name, part, ex=None, t=(0, 1), cut=False, spin=0, ext=False):
    """大量重複件：proto=Builder，mats=(N,4,4)。匯出成 GPU instancing，一萬個也不卡。不可用 shear。"""
    mats = np.asarray(mats, float)
    if len(mats) == 0: print('  ! 空實例', name); return None
    o = add(proto, name, part, ex, t, cut, spin, ext); o['inst'] = len(ST.inst); s = np.linalg.norm(mats[:, :3, :3], axis=1); Rm = mats[:, :3, :3] / s[:, None, :]
    tr = Rm[:, 0, 0] + Rm[:, 1, 1] + Rm[:, 2, 2]; q = np.zeros((len(mats), 4))   # w x y z
    q[:, 0] = np.sqrt(np.maximum(0, 1 + tr)) / 2; q[:, 1] = np.copysign(np.sqrt(np.maximum(0, 1 + Rm[:, 0, 0] - Rm[:, 1, 1] - Rm[:, 2, 2])) / 2, Rm[:, 2, 1] - Rm[:, 1, 2])
    q[:, 2] = np.copysign(np.sqrt(np.maximum(0, 1 - Rm[:, 0, 0] + Rm[:, 1, 1] - Rm[:, 2, 2])) / 2, Rm[:, 0, 2] - Rm[:, 2, 0]); q[:, 3] = np.copysign(np.sqrt(np.maximum(0, 1 - Rm[:, 0, 0] - Rm[:, 1, 1] + Rm[:, 2, 2])) / 2, Rm[:, 1, 0] - Rm[:, 0, 1])
    q /= np.linalg.norm(q, axis=1, keepdims=True); ST.inst.append((o, mats[:, :3, 3], q, s)); return o


def anchor(part, p): ST.anchors[part] = [float(v) for v in p]        # 標籤位置 (選填；預設為零件中心)
def light(p, color='#ffffff', power=1., reach=30.): ST.lights.append(dict(p=[float(v) for v in p], color=color, power=power, reach=reach))   # 最多 4 盞
def view(name, target=(0, 0, 0), dist=100, az=-60, el=20, fov=35, cut=False, explode=0., hide=(), only=()): ST.views.append(dict(name=name, target=target, dist=dist, az=az, el=el, fov=fov, cut=cut, explode=explode, hide=hide, only=only))


# ------------------------------------------------------------------ 全船共用件
def spine(x0, x1, ext=True):
    """中軸脊柱一段 (part=spine)：外殼 r=3.4，內含 4 條列車管、主電纜、水管的外露管線"""
    b = Builder(); L = x1 - x0; b.tube(2.7, 2.4, x0, x1, seg=36, mat='hull_grey')
    n = max(2, int(round(L / 5)))
    for i in range(n + 1): x = x0 + L * i / n; b.tube(3.4, 2.65, max(x0, x - .28), min(x1, x + .28), seg=36, mat='hull_dark', bevel=.08)
    for i in range(8):
        a = i * 45 + 22.5; m = ('steel', 'copper', 'foil_gold', 'frame_white')[i % 4]; p = polar(a, 3.0)[:3, 3]; b.rod((x0, p[1], p[2]), (x1, p[1], p[2]), .2 if i % 2 else .28, 10, m)
    for a in (0, 90, 180, 270): p = polar(a, 2.95)[:3, 3]; b.beam((x0, p[1], p[2]), (x1, p[1], p[2]), .34, .34, 'frame_dark')
    b.greeble(2.7, x0, x1, n=int(L * 5), size=(.15, .7), h=(.05, .3), seed=int(x0 * 10) & 0xffff); return add(b, f'spine_{x0:g}', 'spine', ext=ext)


def collar(x, r=10., ext=True, ex=None, t=(0, 1)):
    """艙段兩端的標準對接環 (part=collar)，環面在 x"""
    b = Builder(); s = 1 if x < 0 else -1; b.tube(r, r - 1.6, min(x, x + s * 1.2), max(x, x + s * 1.2), seg=72, mat='hull_grey', bevel=.12); b.tube(r - 2.2, 3.7, min(x + s * .3, x + s * .8), max(x + s * .3, x + s * .8), seg=72, mat='hull_dark')
    for i in range(12):
        with b.at(polar(i * 30, r, x + s * .6)): b.box((.9, 1.1, .7), (0, 0, .1), 'accent' if i % 3 == 0 else 'frame', .08); b.cyl(.14, -.6, .6, 10, 'steel')
    for i in range(24): b.boxes(polar(np.array([i * 15.]), 3.7, x + s * .55), (.3, .18, r - 5.6), 'frame')
    return add(b, f'collar_{x:g}', 'collar', ex, t, ext=ext)


def person(b, p=(0, 0, 0), rot=0, pose='stand', top='fabric_blue', bottom='fabric_grey', h=1.7):
    """公尺尺度的人 (特寫用)。pose: stand / walk / sit / lie / work"""
    s = h / 1.7
    with b.at(T(*p), R('z', rot), Sc(s), *([T(0, 0, .12), R('x', -90)] if pose == 'lie' else [])):
        hip = .46 if pose == 'sit' else .88; k = {'walk': .22, 'stand': .03, 'work': .06}.get(pose, 0)
        for g in (-1, 1):
            x = g * .1
            if pose == 'sit': kn = (x, .44, .47); ft = (x, .46, .05)
            else: kn = (x, k * g * .6 + .03, .47); ft = (x, k * g, .05)
            b.rod((x, 0, hip), kn, .08, 10, bottom, r2=.062); b.rod(kn, ft, .062, 10, bottom, r2=.045); b.sphere(.065, kn, 10, bottom); b.box((.09, .25, .08), (ft[0], ft[1] + .05, .04), 'paint_dark', .02)
        sh = hip + .52; b.pipe([(0, 0, hip - .05), (0, 0, hip + .2), (0, 0, sh)], .14, 12, top); b.sphere(.15, (0, 0, hip), 12, bottom, squash=1.1); b.rod((-.17, 0, sh), (.17, 0, sh), .075, 10, top)
        for g in (-1, 1):
            S0 = (g * .2, 0, sh); el = (g * .25, .2 if pose in ('work', 'sit') else -k * g * .4, sh - .26); ha = (g * .18, .42, sh - .2) if pose in ('work', 'sit') else (g * .24, -k * g * .8 + .06, sh - .53)
            b.sphere(.072, S0, 10, top); b.rod(S0, el, .058, 9, top, r2=.046); b.rod(el, ha, .046, 9, top, r2=.034); b.sphere(.045, ha, 8, 'skin')
        b.rod((0, 0, sh), (0, .01, sh + .12), .05, 9, 'skin'); b.sphere(.1, (0, .02, sh + .22), 16, 'skin', squash=.85); b.sphere(.108, (0, -.005, sh + .245), 16, 'hair', squash=.86)


# ------------------------------------------------------------------ 輸出
def _apply(v):
    f = v['explode']
    for o in ST.objs:
        e = o.get('ex'); o.location = (0, 0, 0)
        if e and f > 0: k = min(1, max(0, (f - o['t0']) / max(1e-6, o['t1'] - o['t0']))); k = k * k * (3 - 2 * k); o.location = [q * k for q in e]
        p = o['part']; h = (v['cut'] and o.get('cut')) or p in v['hide'] or (v['only'] and p not in v['only'])
        tgt = o.get('_gn'); o.hide_render = bool(h) or tgt is not None
        if tgt: g = bpy.data.objects[tgt]; g.hide_render = bool(h); g.location = o.location


def _gn():
    """預覽用：把實例變成 Geometry Nodes instancing"""
    for i, (o, p, q, s) in enumerate(ST.inst):
        me = bpy.data.meshes.new(f'_p{i}'); me.vertices.add(len(p)); me.vertices.foreach_set('co', p.astype(np.float32).ravel()); a = me.attributes.new('q', 'QUATERNION', 'POINT'); a.data.foreach_set('value', q.astype(np.float32).ravel()); a = me.attributes.new('s', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', s.astype(np.float32).ravel()); g = bpy.data.objects.new(f'_gn{i}', me); bpy.context.scene.collection.objects.link(g)
        ng = bpy.data.node_groups.new(f'_g{i}', 'GeometryNodeTree'); ng.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = ng.nodes; L = ng.links
        gi, go, m2p, iop, ob = N.new('NodeGroupInput'), N.new('NodeGroupOutput'), N.new('GeometryNodeMeshToPoints'), N.new('GeometryNodeInstanceOnPoints'), N.new('GeometryNodeObjectInfo'); ob.inputs[0].default_value = o; ob.transform_space = 'ORIGINAL'
        aq, as_ = N.new('GeometryNodeInputNamedAttribute'), N.new('GeometryNodeInputNamedAttribute'); aq.data_type = 'QUATERNION'; aq.inputs[0].default_value = 'q'; as_.data_type = 'FLOAT_VECTOR'; as_.inputs[0].default_value = 's'
        L.new(gi.outputs[0], m2p.inputs[0]); L.new(m2p.outputs[0], iop.inputs['Points']); L.new(ob.outputs['Geometry'], iop.inputs['Instance']); L.new(aq.outputs['Attribute'], iop.inputs['Rotation']); L.new(as_.outputs['Attribute'], iop.inputs['Scale']); L.new(iop.outputs[0], go.inputs[0])
        g.modifiers.new('g', 'NODES').node_group = ng; o['_gn'] = g.name


def preview(names=None, res=(1280, 760), samples=16):
    from mathutils import Vector
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = samples; sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.view_transform = 'AgX'
    try: sc.eevee.use_raytracing = False; sc.eevee.use_fast_gi = True
    except Exception: pass
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .42, .55, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .35 if not ST.detail else .6
    for (e, en, c) in (((52, 0, -38), 3.6, (1, .95, .88)), ((60, 0, 150), .5, (.6, .75, 1))):
        l = bpy.data.lights.new('sun', 'SUN'); l.energy = en; l.color = c; l.angle = .02; o = bpy.data.objects.new('sun', l); o.rotation_euler = [rad(v) for v in e]; sc.collection.objects.link(o)
    for q in ST.lights:
        l = bpy.data.lights.new('pt', 'POINT'); l.energy = q['power'] * q['reach'] ** 2 * 12; l.color = _hex(q['color']); l.shadow_soft_size = q['reach'] * .03; o = bpy.data.objects.new('pt', l); o.location = q['p']; sc.collection.objects.link(o)
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; _gn(); os.makedirs(os.path.join(ROOT, 'blender', 'preview'), exist_ok=True)
    for v in ST.views:
        if names and v['name'] not in names: continue
        _apply(v); a, e = rad(v['az']), rad(v['el']); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); tg = Vector(v['target']); co.location = tg + d * v['dist']; co.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.angle = rad(v['fov']); cam.clip_start = v['dist'] * .002; cam.clip_end = v['dist'] * 40
        sc.render.filepath = os.path.join(ROOT, 'blender', 'preview', f"{ST.code}_{v['name']}.png"); bpy.ops.render.render(write_still=True); print('PREVIEW', sc.render.filepath)


def export():
    os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True); tris = 0; meta = dict(code=ST.code, lights=ST.lights, anchors=ST.anchors, views=ST.views)
    for o in ST.objs:
        o.location = (0, 0, 0)
        if '_gn' in o: del o['_gn']
        o.hide_render = False
    groups = [('ext', [o for o in ST.objs if o['ext']]), ('int', [o for o in ST.objs if not o['ext']])] if not ST.detail else [('all', ST.objs)]
    for g, objs in groups:
        if not objs: continue
        bn = b''; k = 0
        for o, p, q, s in ST.inst:
            if o not in objs: continue
            # Blender Z-up → glTF Y-up：(x,y,z)->(x,z,-y)
            P = np.c_[p[:, 0], p[:, 2], -p[:, 1]]; Q = np.c_[q[:, 1], q[:, 3], -q[:, 2], q[:, 0]]; Sx = np.c_[s[:, 0], s[:, 2], s[:, 1]]; a = np.c_[P, Q, Sx].astype('<f4'); o['inst_off'] = k; o['inst_n'] = len(a); k += len(a); bn += a.tobytes()
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        fp = os.path.join(ROOT, 'build', f'{ST.code}_{g}'); bpy.ops.export_scene.gltf(filepath=fp + '.glb', use_selection=True, export_extras=True, export_image_format='NONE', export_yup=True, export_apply=False, export_animations=False, export_tangents=False)
        if bn: open(fp + '.inst.bin', 'wb').write(bn)
        elif os.path.exists(fp + '.inst.bin'): os.remove(fp + '.inst.bin')
        nt = 0; it = 0
        for o in objs:
            f = sum(len(p.vertices) - 2 for p in o.data.polygons) if len(o.data.polygons) < 400000 else len(o.data.loops) - 2 * len(o.data.polygons); nt += f; it += f * o.get('inst_n', 1)
        meta[g] = dict(tris=nt, inst_tris=it, objects=len(objs), draws=sum(len(o.data.materials) for o in objs)); print(f'EXPORT {ST.code}_{g}: 物件 {len(objs)}，draw call {meta[g]["draws"]}，獨立三角形 {nt:,}，含實例 {it:,}，{os.path.getsize(fp + ".glb") / 1e6:.1f} MB')
    meta['materials'] = {k: v for k, v in MATS.items() if k not in _BASE}
    meta['parts'] = sorted({o['part'] for o in ST.objs}); json.dump(meta, open(os.path.join(ROOT, 'build', f'{ST.code}.meta.json'), 'w', encoding='utf8'), ensure_ascii=False)
