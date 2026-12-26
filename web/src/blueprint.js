// 藍圖模式：每艘船一套圖紙 (總圖、各艙段、細部、施工機器)，可以縮放、拖動、點零件。
import * as THREE from 'three'
import { Lines } from './blueprint-gl.js'
import { MODULES, CFG, BOTS } from './ship.js'

const W = 1400, H = 910, V = (x, y, z) => new THREE.Vector3(x, y, z), AU = 1.496e11
const PRE = { changdu: 'CD', beiming: 'BM', tunan: 'TN' }[CFG.key], UNIT = { changdu: 100, beiming: 1.5e5, tunan: .3 * AU }[CFG.key]
// 細部圖與施工機器：1 單位等於幾公尺。沒列的是 1:1 公尺；null 表示各零件放大倍率不同，不標尺寸
const DU = { E06: null, E09: null, F04: null, F05: null, F06: null, F10: null, R01: 'x12', R02: 'x3', R03: 'x.4', R04: null, R05: 'x80', R06: 'x20', R07: 'z8', R08: 'x1.1e6' }
// 橫剖面 A–A 切在艙段的哪裡 (單位同模型，由艙段中心起算)
const CUTX = { M02: -7 }
const DIRS = { side: [V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)], top: [V(1, 0, 0), V(0, 0, -1), V(0, 1, 0)], bow: [V(0, 0, -1), V(0, 1, 0), V(1, 0, 0)], stern: [V(0, 0, 1), V(0, 1, 0), V(-1, 0, 0)] }
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`), clamp = (x, a, b) => Math.min(b, Math.max(a, x))
const sci = n => { const e = Math.floor(Math.log10(n)), m = n / 10 ** e; return `${m.toFixed(1)}×10${[...String(e)].map(c => '⁰¹²³⁴⁵⁶⁷⁸⁹'[c]).join('')}` }
const three = v => +v.toPrecision(v >= 100 ? 3 : 2 + (v >= 10))
/** 量到的尺寸和文字說明只差幾個百分點時 (護緣、把手凸出來一點)，用說明裡的數字，兩邊才一致 */
function snap(m, stats, long) {
  let best = m, d = .07; const K = { km: 1e3, AU, m: 1, 公尺: 1, 公分: .01 }
  for (const [k, v] of [...stats ?? [], ...CFG.stats]) { if (!(long ? /長|尺寸|範圍/ : /徑|寬|高|粗|尺寸|範圍|翼展/).test(k)) continue; const u = String(v).match(/(km|AU|公尺|公分|m)(?![²³a-z])/)?.[1]; if (!u) continue; for (const q of String(v).replace(/,/g, '').match(/\d+(\.\d+)?/g) ?? []) { const x = +q * K[u] * (/半徑/.test(k) ? 2 : 1), e = Math.abs(x / m - 1); if (e < d) { d = e; best = x } } }
  return best
}
/** 公尺 → 圖上寫的尺寸 */
function len(m) { if (m >= .2 * AU) return `${+(m / AU).toFixed(1)} AU`; if (m >= 1e6) return `${(+(m / 1000).toPrecision(3)).toLocaleString('en-US')} km`; if (m >= 1000) return `${+(m / 1000).toFixed(m >= 1e5 ? 0 : 1)} km`; if (m >= 1) return `${three(m)} m`; if (m >= .01) return `${three(m * 100)} cm`; return `${three(m * 1000)} mm` }

export class Blueprint {
  constructor(el, ctx) {
    this.el = el; Object.assign(this, ctx); this.cv = el.querySelector('canvas'); this.c = this.cv.getContext('2d'); this.gl = new Lines(this.stage); this.T = { x: 0, y: 0, z: 1 }; this.was = { ...this.T }; this.sheets = new Map(); this.live = true; this.slow = 0; this.bind()
    this.list = [null, ...MODULES.map(m => m.id).filter(i => this.man[i]), ...Object.keys(this.INFO).filter(c => /^[DEF]/.test(c) && this.man[c] && this.INFO[c].host && this.man[this.INFO[c].host] && MODULES.some(m => m.id === this.INFO[c].host)).sort(), ...BOTS]
  }
  // ---------------------------------------------------------------- 圖紙
  kind(c) { return c == null ? 'ship' : MODULES.some(m => m.id === c) ? 'module' : 'detail' }
  no(c) { return `${PRE}-${c ?? '00'}` }
  title(c) { return c == null ? '全船總圖' : this.INFO[c].name }
  async open(code, part = null) {
    const tk = this.tk = (this.tk ?? 0) + 1; this.code = code; this.part = part; this.sheet = null; this.hover = null; this.dirty = true; const kind = this.kind(code)
    if (kind === 'module') await this.need(this.models[code], ['ext', 'int'], '圖面'); else if (kind === 'detail') { this.models[code] ??= this.make(code); await this.need(this.models[code], ['all'], '圖面') }
    if (tk !== this.tk) return; this.relay(); this.fit(true); if (part) this.zoomPart(part)
    if (kind === 'ship') for (const m of MODULES) { const o = this.models[m.id]; if (!o || m.id === CFG.axis || o.loaded.int) continue; await o.load(['ext', 'int']); if (!this.on || tk !== this.tk) return; this.relay() }
  }
  relay() { const k = this.kind(this.code); this.sheet = k === 'ship' ? this.shipSheet() : this.partSheet(this.code, k); this.select(this.part); this.geom = this.dirty = true }
  /** 模型的外框 (未拆解、模型座標)；keep 只算剖面後留下的 */
  box(o, keep, only) {
    const k = `${o.objs.length}${keep}${only ?? ''}`; o._bx ??= {}; if (o._bx[k]) return o._bx[k]; const b = new THREE.Box3(), t = new THREE.Box3()
    for (const q of o.objs) { if (keep && q.cut || only && !only(q)) continue; for (const m of q.meshes) { if (m.material.name === 'field' || /^plasma/.test(m.material.name)) continue; if (m.isInstancedMesh) { if (!m.boundingBox) m.computeBoundingBox(); t.copy(m.boundingBox) } else { if (!m.geometry.boundingBox) m.geometry.computeBoundingBox(); t.copy(m.geometry.boundingBox) } b.union(t.applyMatrix4(m.matrix)) } }
    return o._bx[k] = b
  }
  /** 一張視圖。b 是模型範圍，畫在 (x,y) 為中心、比例 s */
  view(id, name, dir, items, b, cx, cy, s, more = {}) {
    const [r, u, d] = Array.isArray(dir) ? dir : DIRS[dir], c = b.getCenter(V()), z = b.getSize(V()), abs = v => Math.abs(v.x) * z.x + Math.abs(v.y) * z.y + Math.abs(v.z) * z.z, pad = 3, w = abs(r) * s, h = abs(u) * s
    return { id, name, r, u, d, c, R: abs(d) / 2 * 1.04 + .01, s, x: cx - w / 2 - pad, y: cy - h / 2 - pad, w: w + pad * 2, h: h + pad * 2, bw: w, bh: h, items, ...more }
  }
  /** 模型點 → 圖紙座標 */
  at(v, p) { const q = p.clone().sub(v.c); return [v.x + v.w / 2 + q.dot(v.r) * v.s, v.y + v.h / 2 - q.dot(v.u) * v.s] }
  item(o, x = 0, more = {}) { return { o, x, e: 0, cut: false, inside: true, ...more } }

  shipSheet() {
    const M = MODULES.filter(m => m.id !== CFG.axis && this.models[m.id]), O = M.map(m => [m, this.models[m.id]]), out = O.map(([m, o]) => this.item(o, m.x, { inside: false })), cut = O.map(([m, o]) => this.item(o, m.x, { cut: true })), b = new THREE.Box3()
    for (const [m, o] of O) { const q = this.box(o).clone(); q.min.x += m.x; q.max.x += m.x; b.union(q) } const z = b.getSize(V()), S = { w: W, h: H, code: null, views: [], dims: [], marks: [], tags: [], tables: [], notes: [] }
    const x0 = 62, w = 948, room = H - 40 - 150 - 88, s = Math.min(w / z.x, room / (z.y * 2 + z.z)), cx = x0 + w / 2, gap = (room - s * (z.y * 2 + z.z)) / 6; let y = 58 + gap; const c0 = b.getCenter(V())
    const put = (id, name, dir, items, h, extra, more) => { const v = this.view(id, name, dir, items, b, cx, y + extra + h / 2, s, more); S.views.push(v); y += extra + h + gap * 2 + 34; return v }
    const a = put('sec', '縱剖面圖（拆掉近側外殼）', 'side', cut, z.y * s, 38, { far: .6, glass: false }), e = put('out', '右舷外觀圖', 'side', out, z.y * s, 4, {}), t = put('top', '俯視圖', 'top', out, z.z * s, 38, {})
    // 全長與各艙段長度
    const yb = e.y + e.h + 13; for (const m of M) { const [p] = this.at(e, V(m.x - m.len / 2, 0, 0)), [q] = this.at(e, V(m.x + m.len / 2, 0, 0)); S.dims.push({ a: [p, yb], b: [q, yb], t: len(m.len * UNIT), f: 9.4, from: e.y + e.h }) }
    const [p0] = this.at(e, V(-250, 0, 0)), [p1] = this.at(e, V(250, 0, 0)); S.dims.push({ a: [p0, yb + 17], b: [p1, yb + 17], t: `全長 ${CFG.size}`, f: 12, from: yb })
    { const X = e.x - 9 /* 船尾會伸出全長的起點，尺寸線要讓開 */; S.dims.push({ a: [X, t.y + 3], b: [X, t.y + t.h - 3], t: len(snap(z.z * UNIT, CFG.stats)), f: 12, v: true, from: e.x }); S.dims.push({ a: [X, e.y + 3], b: [X, e.y + e.h - 3], t: len(snap(z.y * UNIT, CFG.stats)), f: 12, v: true, from: e.x }) }
    S.marks.push({ k: 'axis', a: this.at(a, V(b.min.x, 0, 0)), b: this.at(a, V(b.max.x, 0, 0)) }, { k: 'axis', a: this.at(e, V(b.min.x, 0, 0)), b: this.at(e, V(b.max.x, 0, 0)) }, { k: 'axis', a: this.at(t, V(b.min.x, 0, 0)), b: this.at(t, V(b.max.x, 0, 0)) })
    for (const m of M) { const [px] = this.at(a, V(m.x, 0, 0)), q = this.box(this.models[m.id]); S.tags.push({ key: m.id, n: this.IDS.indexOf(m.id) + 1, x: px, y: a.y - 20, px, py: this.at(a, V(m.x, q.max.y * .55, 0))[1], v: a, go: true }) }
    // 右欄：船頭、船尾、艙段表
    const rx = 1036, rw = W - 42 - rx, hs = Math.min((rw / 2 - 16) / z.z, 200 / z.y), yy = 66 + z.y * hs / 2; S.views.push(this.view('bow', '船頭', 'bow', out, b, rx + rw / 4, yy, hs), this.view('stern', '船尾', 'stern', out, b, rx + rw * 3 / 4, yy, hs))
    const ty = yy + z.y * hs / 2 + 44; S.tables.push({ x: rx, y: ty, w: rw, h: H - 38 - 118 - 12 - ty, head: ['', '艙段', '長度'], cols: [26, rw - 26 - 78, 78], rows: M.map(m => ({ key: m.id, go: true, c: [this.IDS.indexOf(m.id) + 1, this.INFO[m.id].name, len(m.len * UNIT)] })).concat(this.models[CFG.axis] ? [{ key: CFG.axis, go: true, c: [this.IDS.indexOf(CFG.axis) + 1, this.INFO[CFG.axis].name, '另見分圖'] }] : []) })
    S.scale = s; S.unit = UNIT; S.home = 'sec'; S.tb = { x: rx, y: H - 38 - 118, w: rw, h: 118 }; return S
  }
  /** 長度換算：1 單位幾公尺；沒有統一比例就回 null */
  unit(code, b) { if (this.kind(code) === 'module') return UNIT; const u = DU[code]; if (u === null) return null; if (u === undefined) return 1; const z = b.getSize(V()), v = +u.slice(1); return v / (u[0] === 'x' ? z.x : z.y) }

  partSheet(code, kind) {
    const o = this.models[code], I = this.INFO[code], mod = kind === 'module', b = this.box(o), z = b.getSize(V()), S = { w: W, h: H, code, views: [], dims: [], marks: [], tags: [], tables: [], notes: [] }, u = this.unit(code, b); S.unit = u
    const it = (e, cut, inside = true) => [this.item(o, 0, { e, cut, inside })], hasCut = o.objs.some(q => q.cut), lx = 62, lw = 800, top = 62, bot = H - 40
    {
      // 左邊四張：外觀側視、正視、縱剖面、橫剖面 A–A (細部圖改成正視、側視、俯視、組合圖)
      const wB = z.z, h2 = mod ? z.y : z.z, padX = 92, padY = 190, s = Math.min((lw - padX) / (z.x + wB), (bot - top - padY) / (z.y + h2)), gx = (lw - padX - s * (z.x + wB)) / 2, gy = (bot - top - padY - s * (z.y + h2)) / 2
      const c1 = lx + 44 + gx * .7 + z.x * s / 2, c2 = c1 + z.x * s / 2 + 48 + gx * .6 + wB * s / 2, r1 = top + 26 + gy * .7 + z.y * s / 2, r2 = r1 + z.y * s / 2 + 106 + gy * .6 + h2 * s / 2; S.scale = s
      if (mod) {
        const xs = CUTX[code] ?? 0, side = this.view('out', '右舷外觀圖', 'side', it(0, false), b, c1, r1, s), front = this.view('bow', '從船頭看', 'bow', it(0, false), b, c2, r1, s), sec = this.view('sec', '縱剖面圖（拆掉近側外殼）', 'side', it(0, true), b, c1, r2, s, { far: .6, glass: false }), cr = this.view('aa', '橫剖面圖 A–A', 'bow', it(0, false), b, c2, r2, s, { clip: new THREE.Vector4(1, 0, 0, -(xs + .013)), far: 1, clipX: xs })
        S.views.push(side, front, sec, cr); const [ax, ay] = this.at(side, V(xs, b.max.y, 0)), [, az] = this.at(side, V(xs, b.min.y, 0)); S.marks.push({ k: 'cut', x: ax, y0: ay - 9, y1: az + 9 }); for (const v of [side, sec]) S.marks.push({ k: 'axis', a: this.at(v, V(b.min.x, 0, 0)), b: this.at(v, V(b.max.x, 0, 0)) }); for (const v of [front, cr]) S.marks.push({ k: 'cross', p: this.at(v, V(0, 0, 0)), w: v.w / 2, h: v.h / 2, v })
        this.dim(S, side, b, u, code); this.dimW(S, front, u); S.home = 'sec'
      } else {
        const d = this.camOf(code, 'hero'), f = this.view('out', hasCut ? '正視圖（切開）' : '正視圖', 'side', it(0, hasCut), b, c1, r1, s, { glass: code !== 'E05' /* 海水擋住水下的東西 */ }), sd = this.view('bow', '側視圖', 'bow', it(0, false), b, c2, r1, s), tp = this.view('top', '俯視圖', 'top', it(0, false), b, c1, r2, s); S.views.push(f, sd, tp); this.iso(S, 'iso', hasCut ? '組合圖（切開）' : '組合圖', o, it(0, hasCut), d, c2, r2, Math.max(wB * s, lx + lw - (c1 + z.x * s / 2) - 30), Math.max(h2 * s, 150)); this.dim(S, f, b, u, code); this.dimW(S, sd, u); S.home = 'out'
      }
    }
    const rx = 890, rw = W - 42 - rx, n = I.parts.length, rowH = Math.min(21, 372 / (n + 1)), th = rowH * (n + 1), tbY = H - 38 - 96, ty = tbY - 12 - th
    this.iso(S, 'ex', '拆解圖', o, it(1, false), this.camOf(code, 'ex'), rx + rw / 2, (46 + ty - 34) / 2 + 12, rw - 20, ty - 34 - 46 - 58)
    S.tables.push({ x: rx, y: ty, w: rw, h: th, rowH, head: ['', '零件', '用途'], cols: [28, 150, rw - 178], rows: I.parts.map((p, i) => ({ key: p.id, c: [i + 1, p.name, p.role] })) }); S.tb = { x: rx, y: tbY, w: rw, h: 96 }
    const ex = S.views.find(v => v.id === 'ex'), mainV = S.views.find(v => v.id === S.home); 
    // 兩張圖都被擋住的零件，用虛線指到它在拆解圖裡的位置
    const a = this.gl.probe(mainV), e = this.gl.probe(ex), q = V(); for (const p of I.parts) if (!a.has(p.id) && !e.has(p.id) && o.anchor(p.id, q)) { const d = q.clone().sub(ex.c); e.set(p.id, { x: d.dot(ex.r), y: d.dot(ex.u), n: 1, hid: true }) }
    this.callouts(S, ex, o, I, e); this.callouts(S, mainV, o, I, a, !mod); return S
  }
  camOf(code, n) { const v = this.man[code].views.find(v => v.name === n) ?? this.man[code].views[0], a = v.az * Math.PI / 180, e = v.el * Math.PI / 180, d = V(Math.cos(a) * Math.cos(e), Math.sin(e), -Math.sin(a) * Math.cos(e)), r = V(0, 1, 0).cross(d).normalize(); return [r, d.clone().cross(r), d] }
  /** 立體圖：依取樣點找範圍，塞進 w×h 的格子 */
  iso(S, id, name, o, items, [r, u, d], cx, cy, w, h) {
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], p = V(); for (const q of o.points(items[0].e, items[0].cut)) { p.set(...q); [r, u, d].forEach((a, i) => { const k = p.dot(a); lo[i] = Math.min(lo[i], k); hi[i] = Math.max(hi[i], k) }) }
    const m = [0, 1, 2].map(i => (lo[i] + hi[i]) / 2), z = [0, 1, 2].map(i => (hi[i] - lo[i]) * 1.05 + .01), s = Math.min(w / z[0], h / z[1]), c = V().addScaledVector(r, m[0]).addScaledVector(u, m[1]).addScaledVector(d, m[2]); S.views.push({ id, name, r, u, d, c, R: z[2] * .7, s, x: cx - z[0] * s / 2, y: cy - z[1] * s / 2, w: z[0] * s, h: z[1] * s, bw: z[0] * s, bh: z[1] * s, items, iso: true, far: .5 })
  }
  dim(S, v, b, u, code) {      // 側視圖：長度在下、高度在左
    if (!u) return; const y = v.y + v.h + 24, x = v.x - 20, m = MODULES.find(m => m.id === code), I = this.INFO[code].stats, long = code === CFG.axis || !m ? 0 : m.len, [p] = long ? this.at(v, V(-long / 2, 0, 0)) : [v.x + 3], [q] = long ? this.at(v, V(long / 2, 0, 0)) : [v.x + v.w - 3]
    S.dims.push({ a: [p, y], b: [q, y], t: (code === CFG.axis ? '樣段 ' : '') + len(long ? long * u : snap((b.max.x - b.min.x) * u, I, true)), f: 13, from: v.y + v.h }, { a: [x, v.y + 3], b: [x, v.y + v.h - 3], t: len(snap((b.max.y - b.min.y) * u, I)), f: 13, v: true, from: v.x })
  }
  dimW(S, v, u) { if (u) { const y = v.y + v.h + 24; S.dims.push({ a: [v.x + 3, y], b: [v.x + v.w - 3, y], t: len(snap(v.bw / v.s * u, this.INFO[S.code].stats)), f: 13, from: v.y + v.h }) } }
  /** 編號圈：先看零件露在哪裡，再沿視圖上下排開 */
  callouts(S, v, o, I, seen, low) {
    const P = I.parts.map((p, i) => ({ key: p.id, n: i + 1, q: seen.get(p.id) })).filter(p => p.q).map(p => ({ ...p, v, px: v.x + v.w / 2 + p.q.x * v.s, py: v.y + v.h / 2 - p.q.y * v.s })), n = P.length; if (!n) return
    P.sort((a, b) => a.py - b.py); const half = Math.ceil(n / 2), g = 25, x0 = v.iso ? 902 : 60, x1 = v.iso ? W - 54 : 860
    for (const [row, y] of [[P.slice(0, half), v.y - 17], [P.slice(half), v.y + v.h + (low ? 46 : 17)]]) { row.sort((a, b) => a.px - b.px); const X = row.map(p => p.px); for (let k = 0; k < 60; k++) for (let i = 1; i < X.length; i++) { const d = g - (X[i] - X[i - 1]); if (d > 0) { X[i] += d / 2; X[i - 1] -= d / 2 } } const over = Math.max(0, X.at(-1) - x1), un = Math.max(0, x0 - X[0]); row.forEach((p, i) => S.tags.push({ ...p, x: X[i] - over + un, y })) }
  }

  // ---------------------------------------------------------------- 操作
  free() { return { w: this.cv.clientWidth, h: this.cv.clientHeight } }
  fitT(r, pad = 0) { const { w, h } = this.free(), ph = innerWidth <= 820, t = ph ? 56 : 66, b = ph ? 62 : 80, m = ph ? 8 : 20, z = Math.min((w - m * 2) / (r[2] + pad * 2), (h - t - b) / (r[3] + pad * 2)); return { z, x: w / 2 - (r[0] + r[2] / 2) * z, y: t + (h - t - b) / 2 - (r[1] + r[3] / 2) * z } }
  fit(now) { this.to(this.fitT([0, 0, W, H]), now) }
  to(t, now) { if (now || this.reduce) { this.T = { ...t }; this.tw = null } else this.tw = { a: { ...this.T }, b: t, k: 0 }; this.geom = this.dirty = true }
  zoom(f, x, y) { const { w, h } = this.free(); x ??= w / 2; y ??= h / 2; const lo = this.fitT([0, 0, W, H]).z * .7, z = clamp(this.T.z * f, lo, 200); f = z / this.T.z; this.tw = null; this.T = { z, x: x - (x - this.T.x) * f, y: y - (y - this.T.y) * f }; this.keep(); this.geom = this.dirty = true }
  keep() { const { w, h } = this.free(), T = this.T, m = 90; T.x = clamp(T.x, m - W * T.z, w - m); T.y = clamp(T.y, m + 40 - H * T.z, h - m - 40) }
  zoomView(v) { this.to(this.fitT([v.x, v.y, v.w, v.h], 34)) }
  /** 把鏡頭帶到零件上 */
  zoomPart(id) { const t = this.sheet?.tags.filter(t => t.key === id), v = t?.find(t => t.v.id === this.sheet.home) ?? t?.[0]; if (!v) return; const w = Math.max(v.v.w * .55, 150), h = w * .6; this.to(this.fitT([v.px - w / 2, v.py - h / 2, w, h])) }
  select(id) { this.part = id || null; const o = this.models[this.code]; this.gl.edge.uniforms.sel.value.set(...(id && o ? this.gl.ids(o, id) : [-9, -9])); this.lines = this.dirty = true }
  setHover(k) { if (k === this.hover) return; this.hover = k; const o = this.code == null ? this.models[k] : this.models[this.code]; this.gl.edge.uniforms.hov.value.set(...(k && o ? this.gl.ids(o, this.code == null ? null : k) : [-9, -9])); this.lines = this.dirty = true; this.cv.style.cursor = k ? 'pointer' : '' }
  /** 游標下面是什麼：編號圈、表格列，或圖上的零件 */
  under(x, y) {
    const S = this.sheet; if (!S) return null; const T = this.T, p = (x - T.x) / T.z, q = (y - T.y) / T.z, R = Math.max(12, 13 / T.z); let b = null, d = R; for (const t of S.tags) { const e = Math.hypot(t.x - p, t.y - q); if (e < d) { d = e; b = t } } if (b) return b.key
    for (const t of S.tables) if (p > t.x && p < t.x + t.w && q > t.y && q < t.y + t.h) { const rh = t.h / (t.rows.length + 1), i = Math.floor((q - t.y) / rh) - 1; return t.rows[i]?.key ?? null }
    const h = this.fresh && this.gl.pick(x, y); return h ? this.code == null ? h.model.code : h.part : null
  }
  tip(k, x, y) { const t = document.querySelector('#tip'); if (!k) { t.hidden = true; return } const I = this.code == null ? this.INFO[k] : this.INFO[this.code].parts.find(p => p.id === k); if (!I) { t.hidden = true; return } t.innerHTML = `<b>${esc(I.name)}</b>${esc(this.code == null ? I.tagline : I.role)}`; t.hidden = false; t.style.transform = `translate(${Math.min(x + 16, innerWidth - 290)}px,${Math.min(y + 18, innerHeight - 90)}px)` }
  bind() {
    const c = this.cv, P = new Map(); let moved = 0, pin = null, lastTap = 0, wait = 0
    c.addEventListener('wheel', e => { e.preventDefault(); this.tip(null); this.zoom(Math.exp(-clamp(e.deltaY, -240, 240) * .0022), e.offsetX, e.offsetY) }, { passive: false })
    c.addEventListener('pointerdown', e => { c.setPointerCapture(e.pointerId); P.set(e.pointerId, [e.offsetX, e.offsetY]); if (P.size === 1) moved = 0; pin = null; this.tw = null })
    c.addEventListener('pointermove', e => {
      const o = P.get(e.pointerId), x = e.offsetX, y = e.offsetY; if (!o) { if (e.pointerType === 'mouse') { this.mouse = [x, y]; this.dirty = true } return }
      if (P.size === 1) { const dx = x - o[0], dy = y - o[1]; moved += Math.hypot(dx, dy); if (moved > 5) { this.tip(null); this.T.x += dx; this.T.y += dy; this.keep(); this.geom = this.dirty = true } P.set(e.pointerId, [x, y]) }
      else { P.set(e.pointerId, [x, y]); moved = 99; const [a, b] = [...P.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]), mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2; if (pin) { this.T.x += mx - pin[1]; this.T.y += my - pin[2]; this.zoom(d / pin[0], mx, my) } pin = [d, mx, my] }
    })
    const up = e => { if (!P.delete(e.pointerId)) return; pin = null; if (P.size || moved > 5 || e.type === 'pointercancel') { if (P.size) moved = 99; return } const k = this.under(e.offsetX, e.offsetY), t = performance.now(); if (t - lastTap < 320) { lastTap = 0; clearTimeout(wait); const S = this.sheet, p = (e.offsetX - this.T.x) / this.T.z, q = (e.offsetY - this.T.y) / this.T.z, v = S?.views.find(v => p > v.x && p < v.x + v.w && q > v.y && q < v.y + v.h); if (v) this.zoomView(v); else this.fit(); return } lastTap = t; this.tip(null); if (this.code == null) { if (k) wait = setTimeout(() => { if (this.on && this.code == null) this.cb(k) }, 260) /* 總圖點一下會換頁，先等等看是不是點兩下 */ } else this.cb(k) }
    c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up); c.addEventListener('pointerleave', () => { this.mouse = null; this.tip(null); this.setHover(null) })
  }

  // ---------------------------------------------------------------- 每格
  frame(dt, raw) {
    const { w, h } = this.free(); if (w !== this.cw || h !== this.ch) { const first = !this.cw; this.cw = w; this.ch = h; if (!first && this.sheet) this.fit(true); this.geom = this.dirty = true }
    if (this.tw) { const t = this.tw; t.k = Math.min(1, t.k + dt / .55); const e = 1 - (1 - t.k) ** 3, z = Math.exp(Math.log(t.a.z) * (1 - e) + Math.log(t.b.z) * e), f = Math.abs(t.b.z - t.a.z) < 1e-6 ? e : (z - t.a.z) / (t.b.z - t.a.z); const mx = (a, b) => a + (b - a) * f; this.T = { z, x: mx(t.a.x, t.b.x), y: mx(t.a.y, t.b.y) }; this.geom = this.dirty = true; if (t.k >= 1) { this.T = { ...t.b }; this.tw = null } }
    const now = performance.now(); if (this.geom) { this.since = now; this.geom = false; this.stale = true }
    if (!this.dirty && !this.stale) return
    this.gl.size(this.stage.w, this.stage.h); const S = this.sheet, views = S?.views ?? []
    if (this.stale && S && (this.live || now - this.since > 130)) { this.gl.draw(views, this.T, w, h, true); this.was = { ...this.T }; this.stale = false; this.lines = false; if (this.busy) { this.slow = raw > 48 ? this.slow + 1 : Math.max(0, this.slow - 2); if (this.slow > 14) this.live = false /* 顯示卡跟不上：拖動時先移舊圖，停下來再重畫 */ } this.busy = true; this.dirty = true } else { this.busy = false; if (this.lines && S && !this.stale) { this.gl.draw(views, this.was, w, h, false); this.lines = false } }
    this.fresh = !this.stale && S; if (this.mouse && this.fresh && !this.tw) { const k = this.under(...this.mouse); this.setHover(k); this.tip(k, ...this.mouse); if (this.lines) { this.gl.draw(views, this.was, w, h, false); this.lines = false } }
    this.gl.present(this.T, this.was, { w: W, h: H }); this.ink(); this.dirty = !!(this.stale || this.tw)
  }
  // ---------------------------------------------------------------- 尺寸線、文字、表格
  ink() {
    const c = this.c, D = Math.min(2, devicePixelRatio || 1), { w, h } = this.free(), T = this.T, z = T.z, S = this.sheet; if (this.cv.width !== Math.round(w * D) || this.cv.height !== Math.round(h * D)) { this.cv.width = Math.round(w * D); this.cv.height = Math.round(h * D) }
    c.setTransform(D, 0, 0, D, 0, 0); c.clearRect(0, 0, w, h); if (!S) return; const X = x => x * z + T.x, Y = y => y * z + T.y, INK = '#eaf3ff', HOT = '#ff9a62', phone = innerWidth <= 820
    const line = (x0, y0, x1, y1, lw = 1, dash) => { c.lineWidth = lw; c.setLineDash(dash ?? []); c.beginPath(); c.moveTo(X(x0), Y(y0)); c.lineTo(X(x1), Y(y1)); c.stroke(); c.setLineDash([]) }
    const box = (x, y, bw, bh, lw = 1) => { c.lineWidth = lw; c.strokeRect(X(x), Y(y), bw * z, bh * z) }
    const FONT = '"Noto Sans TC","Microsoft JhengHei",sans-serif', text = (t, x, y, f, o = {}) => { let p = f * z; if (o.min && p < o.min) p = o.min; if (p < 5.5) return 0; c.font = `${o.b ?? 500} ${p}px ${o.num ? 'Barlow,' : ''}${FONT}`; c.textAlign = o.a ?? 'left'; c.textBaseline = o.base ?? 'middle'; let s = String(t); if (o.w) { const m = o.w * z; if (c.measureText(s).width > m) { while (s.length > 1 && c.measureText(s + '…').width > m) s = s.slice(0, -1); s += '…' } } c.fillText(s, X(x), Y(y)); return c.measureText(s).width / z }
    c.strokeStyle = c.fillStyle = INK; c.lineCap = 'round'; const thin = clamp(z * .9, .6, 1.4)
    // 圖框與分區
    c.globalAlpha = .9; box(26, 26, W - 52, H - 52, clamp(z * 2, 1, 3)); c.globalAlpha = .5; box(10, 10, W - 20, H - 20, thin); for (let i = 0; i < 8; i++) { const x = 26 + (W - 52) * i / 8; if (i) { line(x, 10, x, 26, thin); line(x, H - 26, x, H - 10, thin) } for (const y of [18, H - 18]) text(i + 1, x + (W - 52) / 16, y, 10, { a: 'center', num: 1 }) } for (let i = 0; i < 6; i++) { const y = 26 + (H - 52) * i / 6; if (i) { line(10, y, 26, y, thin); line(W - 26, y, W - 10, y, thin) } for (const x of [18, W - 18]) text('ABCDEF'[i], x, y + (H - 52) / 12, 10, { a: 'center', num: 1 }) } c.globalAlpha = 1
    // 視圖名稱、比例線
    for (const v of S.views) { const ty = v.id === 'ex' || v.tagTop ? v.y - 44 : S.code == null && v.id === 'sec' ? v.y - 46 : v.y - (S.tags.some(t => t.v === v) ? 44 : S.code && v.id === 'out' && S.marks.some(m => m.k === 'cut') ? 30 : 14); const x = v.id === 'bow' && S.code == null || v.id === 'stern' ? v.x + v.w / 2 : v.x; const mid = x !== v.x; text(phone && z < .42 ? v.name.replace(/（.*/, '') : v.name, x, ty, 14, { b: 700, min: phone ? 8 : 10, a: mid ? 'center' : 'left' }) }
    // 中心線、剖切線
    c.lineWidth = thin; for (const m of S.marks) { c.globalAlpha = .6; const k = z * 1.1, d = [14 * k, 4 * k, 2 * k, 4 * k]; if (m.k === 'axis') line(m.a[0] - 12, m.a[1], m.b[0] + 12, m.b[1], thin * .8, d); else if (m.k === 'cross') { line(m.p[0] - m.w - 6, m.p[1], m.p[0] + m.w + 6, m.p[1], thin * .8, d); line(m.p[0], m.p[1] - m.h - 6, m.p[0], m.p[1] + m.h + 6, thin * .8, d) }
      else { c.globalAlpha = 1; line(m.x, m.y0, m.x, m.y1, thin, d); for (const y of [m.y0, m.y1]) { line(m.x, y, m.x - 13, y, thin * 1.5); this.arrow(X(m.x - 15), Y(y), Math.PI, 6 * z); text('A', m.x + 9, y, 12, { b: 700, a: 'center', num: 1 }) } } } c.globalAlpha = 1
    // 尺寸線
    for (const d of S.dims) { const [ax, ay] = d.a, [bx, by] = d.b; c.globalAlpha = .55; if (d.v) { line(ax - 4, ay, d.from, ay, thin * .8); line(ax - 4, by, d.from, by, thin * .8) } else { line(ax, d.from, ax, ay + 4, thin * .8); line(bx, d.from, bx, by + 4, thin * .8) } c.globalAlpha = 1; const p = d.f * z, mx = (ax + bx) / 2, my = (ay + by) / 2, a = p * .5; c.font = `600 ${p}px Barlow,${FONT}`; const tw = p < 5.5 ? 0 : c.measureText(d.t).width / z / 2 + 4, L = (d.v ? by - ay : bx - ax) / 2
      if (!tw) line(ax, ay, bx, by, thin); else if (L > tw) { if (d.v) { line(ax, ay, ax, my - tw, thin); line(ax, my + tw, ax, by, thin) } else { line(ax, ay, mx - tw, ay, thin); line(mx + tw, ay, bx, ay, thin) } } if (d.v) { this.arrow(X(ax), Y(ay), -Math.PI / 2, a); this.arrow(X(bx), Y(by), Math.PI / 2, a) } else { this.arrow(X(ax), Y(ay), Math.PI, a); this.arrow(X(bx), Y(by), 0, a) }
      if (!tw) continue; c.save(); c.translate(X(mx), Y(my)); if (d.v) c.rotate(-Math.PI / 2); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(d.t, 0, p * .04); c.restore() }
    // 引線與編號
    const hot = k => k === this.part || k === this.hover; if (z > .42) for (const pass of [0, 1]) for (const t of S.tags) { const on = hot(t.key); if (+on !== pass) continue; c.strokeStyle = c.fillStyle = on ? HOT : INK; const r = Math.max(9.5 * z, 7.5), dx = t.px - t.x, dy = t.py - t.y, l = Math.hypot(dx, dy) || 1; c.globalAlpha = on ? 1 : .72; line(t.x + dx / l * r / z, t.y + dy / l * r / z, t.px, t.py, on ? 1.6 : thin * .9, t.q?.hid ? [4, 4] : null); c.globalAlpha = 1; c.beginPath(); c.arc(X(t.px), Y(t.py), on ? 3 : 2, 0, 7); c.fill(); c.beginPath(); c.arc(X(t.x), Y(t.y), r, 0, 7); c.fillStyle = on ? HOT : '#134a86'; c.fill(); c.lineWidth = 1.2; c.stroke(); c.fillStyle = on ? '#14171b' : INK; c.font = `600 ${Math.max(11 * z, 9.5)}px Barlow,sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(t.n, X(t.x), Y(t.y) + .5) } c.strokeStyle = c.fillStyle = INK
    // 表格
    for (const t of S.tables) { const rh = t.h / (t.rows.length + 1), f = Math.min(12, rh * .62); c.globalAlpha = .12; c.fillRect(X(t.x), Y(t.y), t.w * z, rh * z); c.globalAlpha = 1; box(t.x, t.y, t.w, t.h, thin * 1.3); let x = t.x; t.cols.forEach((cw, i) => { if (i) { c.globalAlpha = .5; line(x, t.y, x, t.y + t.h, thin * .8); c.globalAlpha = 1 } text(t.head[i], x + 8, t.y + rh / 2, f, { b: 700, w: cw - 12 }); x += cw })
      t.rows.forEach((r, k) => { const y = t.y + rh * (k + 1); if (hot(r.key)) { c.fillStyle = HOT; c.globalAlpha = .28; c.fillRect(X(t.x), Y(y), t.w * z, rh * z); c.fillStyle = INK; c.globalAlpha = 1 } c.globalAlpha = .28; line(t.x, y, t.x + t.w, y, thin * .7); c.globalAlpha = 1; let x = t.x; r.c.forEach((v, i) => { text(v, i ? x + 8 : x + t.cols[0] / 2, y + rh / 2, f, { a: i ? 'left' : 'center', num: !i, w: i ? t.cols[i] - 12 : 0, b: i === 1 ? 700 : 500 }); x += t.cols[i] }) }) }
    this.block(S, text, line, box, thin)
  }
  arrow(x, y, a, l) { const c = this.c; if (l < 2) return; c.beginPath(); c.moveTo(x, y); c.lineTo(x - l * Math.cos(a - .3), y - l * Math.sin(a - .3)); c.lineTo(x - l * Math.cos(a + .3), y - l * Math.sin(a + .3)); c.closePath(); c.fill() }
  block(S, text, line, box, thin) {      // 標題欄
    const { x, y, w, h } = S.tb, c = this.c, i = this.list.indexOf(S.code), r = h / 4, k = w * .56; box(x, y, w, h, thin * 1.6); line(x, y + r * 2, x + w, y + r * 2, thin); line(x, y + r * 3, x + w, y + r * 3, thin * .8); line(x + k, y + r * 2, x + k, y + h, thin * .8)
    text(this.title(S.code), x + 12, y + r * 1.02, Math.min(24, r * .92), { b: 900, w: w - 130 }); text(CFG.name, x + w - 12, y + r * 1.02, 15, { b: 700, a: 'right' }); const f = Math.min(11.5, r * .46), cell = (a, b, X, Y, W) => { c.globalAlpha = .7; const q = text(a, X + 12, Y + r / 2, f); c.globalAlpha = 1; text(b, X + 12 + q + 8, Y + r / 2, f + .5, { b: 700, w: W - q - 28 }) }
    const sc = S.unit ? S.unit * 1000 / (S.scale * 841 / W) : 0; cell('圖號', this.no(S.code), x, y + r * 2, k); cell('張次', `${i + 1} / ${this.list.length}`, x + k, y + r * 2, w - k); cell('比例', sc ? `1 : ${sc >= 1e8 ? sci(sc) : (+sc.toPrecision(2)).toLocaleString('en-US')}（A1 紙）` : '示意，未按比例', x, y + r * 3, k); cell('備註', '科幻設定圖', x + k, y + r * 3, w - k)
  }
}
