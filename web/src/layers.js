// 「一層一層打開」：零件留在原地，切成幾層，點一下就掀開一層。旁邊的東西都不動，疊在它上面的會一起被抬起來。
import * as THREE from 'three'
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), I4 = new THREE.Matrix4()
const box = () => [1e9, 1e9, 1e9, -1e9, -1e9, -1e9], grow = (b, x, y, z) => { if (x < b[0]) b[0] = x; if (y < b[1]) b[1] = y; if (z < b[2]) b[2] = z; if (x > b[3]) b[3] = x; if (y > b[4]) b[4] = y; if (z > b[5]) b[5] = z }, join = (a, b) => { grow(a, b[0], b[1], b[2]); grow(a, b[3], b[4], b[5]) }

/** 零件 → 一塊塊相連的面 (位置都換算到整個模型的座標) */
async function gather(objs, breathe) {
  const out = [], only = objs.every(o => o.meshes.every(m => m.material.name === 'field')), v = V(), M = new THREE.Matrix4()
  for (const o of objs) for (const m of o.meshes) {
    if (m.material.name === 'field' && !only) continue; const g = m.geometry, a = g.attributes.position, W = o.grp.matrix.clone().multiply(o.sp.matrix).multiply(m.matrix)
    if (m.isInstancedMesh) { if (!g.boundingBox) g.computeBoundingBox(); for (let i = 0; i < m.count; i++) { m.getMatrixAt(i, M); const e = g.boundingBox.clone().applyMatrix4(M.premultiply(W)); out.push({ m, W, i, b: [e.min.x, e.min.y, e.min.z, e.max.x, e.max.y, e.max.z] }); if (!(i & 1023) && !await breathe()) return null } continue }
    const n = a.count, pos = new Float32Array(n * 3), idx = g.index ? g.index.array : Uint32Array.from({ length: n }, (_, i) => i); if (!g.boundingBox) g.computeBoundingBox(); const q0 = g.boundingBox.min, q1 = g.boundingBox.getSize(v), s = 16383 / Math.max(q1.x, q1.y, q1.z, 1e-9), ox = q0.x, oy = q0.y, oz = q0.z
    const par = new Int32Array(n), key = new Map(), find = i => { while (par[i] !== i) i = par[i] = par[par[i]]; return i }
    for (let i = 0; i < n; i++) { const x = a.getX(i), y = a.getY(i), z = a.getZ(i), k = (Math.round((x - ox) * s) * 16384 + Math.round((y - oy) * s)) * 16384 + Math.round((z - oz) * s), j = key.get(k); if (j === undefined) { key.set(k, i); par[i] = i } else par[i] = j; v.set(x, y, z).applyMatrix4(W); pos[i * 3] = v.x; pos[i * 3 + 1] = v.y; pos[i * 3 + 2] = v.z; if (!(i & 8191) && !await breathe()) return null }
    for (let i = 0; i < idx.length; i += 3) { const x = find(idx[i]), y = find(idx[i + 1]); if (y !== x) par[y] = x; const w = find(idx[i + 2]), r = find(x); if (w !== r) par[w] = r; if (!(i % 24576) && !await breathe()) return null }
    const by = new Map(); for (let i = 0; i < idx.length; i += 3) { const r = find(idx[i]); let c = by.get(r); if (!c) by.set(r, c = { m, W, tri: [], b: box(), pos }); c.tri.push(idx[i], idx[i + 1], idx[i + 2]); for (let k = 0; k < 3; k++) { const j = idx[i + k] * 3; grow(c.b, pos[j], pos[j + 1], pos[j + 2]) } if (!(i % 24576) && !await breathe()) return null } for (const c of by.values()) out.push(c)
  }
  for (const a of out) a.d = Math.hypot(a.b[3] - a.b[0], a.b[4] - a.b[1], a.b[5] - a.b[2]); return out
}
/** 切面挑在碰到最少東西的高度，樓板、接縫自然會被選到 */
function planes(atoms, B, ax, n) {
  const lo = B[ax], H = B[ax + 3] - lo, K = 96, cost = new Float32Array(K + 1)
  for (const a of atoms) { const p = Math.ceil((a.b[ax] - lo) / H * K + .15), q = Math.floor((a.b[ax + 3] - lo) / H * K - .15); for (let i = Math.max(0, p); i <= Math.min(K, q); i++) cost[i] += a.d * (a.tri ? 1 : 2) }
  const pick = n => { const out = []; let sum = 0; for (let i = 1; i < n; i++) { const c = i / n * K, w = K / n * .42; let best = Math.round(c), bc = 1e18; for (let k = Math.ceil(c - w); k <= c + w; k++) { const e = cost[k] * (1 + .25 * Math.abs(k - c) / w) + 1e-6 * Math.abs(k - c); if (e < bc) { bc = e; best = k } } const p = lo + best / K * H; if (!out.length || p > out[out.length - 1] + H * .02) { out.push(p); sum += bc } } return { out, e: sum / (out.length || 1) } }
  return (Array.isArray(n) ? n : [n]).map(pick).reduce((a, b) => b.e < a.e * .92 ? b : a).out      // 幾層都可以的時候，挑最合樓板位置的那種
}
/** 跨在切面上的三角形，照切面裁成兩邊 */
function clip(A, ax, P, put) {
  const cut = (poly, p, up) => { const out = []; for (let i = 0; i < poly.length; i++) { const a = poly[i], b = poly[(i + 1) % poly.length], x = up ? a[3] - p : p - a[3], y = up ? b[3] - p : p - b[3]; if (x >= 0) out.push(a); if (x > 0 !== y > 0 && x !== y) { const t = x / (x - y); out.push(a.map((v, k) => v + (b[k] - v) * t)) } } return out }
  for (let i = 0; i < A.length; i += 3) { const s = [0, 1, 2].map(k => P.pos[A[i + k] * 3 + ax]); let poly = [[1, 0, 0, s[0]], [0, 1, 0, s[1]], [0, 0, 1, s[2]]]; for (let l = 0; l < P.at.length && poly.length > 2; l++) { const lowr = cut(poly, P.at[l], false); if (lowr.length > 2) put(l, A, i, lowr); poly = cut(poly, P.at[l], true) } if (poly.length > 2) put(P.at.length, A, i, poly) }
}

export class Layers {
  constructor({ stage, reduce }) { Object.assign(this, { stage, reduce }); this.on = false; this.list = []; this.k = 0; this.job = 0 }
  get n() { return this.list.length }
  get proxies() { return this.on ? this.px : [] }
  /** 切成幾層。回傳 false 代表中途被取消或切不出來 */
  async open(model, part, ready = () => true) {
    this.close(); const job = ++this.job; this.busy = true; let t0 = performance.now(); const live = () => job === this.job, breathe = async () => { if (performance.now() - t0 > 7) { await new Promise(r => setTimeout(r)); t0 = performance.now() } return live() }
    try {
      for (const t = performance.now(); (model.ck !== (model.cut ? 1 : 0) || !model.inside || !ready()) && live() && performance.now() - t < 6000;) await new Promise(r => setTimeout(r, 40)); if (!live()) return false
      const objs = (model.parts.get(part)?.objs ?? []).filter(o => o.grp.visible && o.sp.visible); if (!objs.length) return false; const atoms = await gather(objs, breathe); if (!atoms?.length) return false
      const B = box(); for (const a of atoms) join(B, a.b); const Z = [B[3] - B[0], B[4] - B[1], B[5] - B[2]], flat = Math.max(Z[0], Z[2]), ax = Z[1] > flat * .13 ? 1 : Z[0] >= Z[2] ? 0 : 2, n0 = clamp(Math.round(2.4 + 3.6 * Z[1] / (flat || 1)), 3, 6), n = ax === 1 ? [n0, n0 + 1, Math.max(3, n0 - 1)] : 5
      const at = planes(atoms, B, ax, n), N = at.length + 1, layer = x => { let l = 0; while (l < at.length && x > at[l]) l++; return l }, G = Array.from({ length: N }, () => new Map()), of = (l, a) => { let q = G[l].get(a.m); if (!q) G[l].set(a.m, q = { a, tri: [], inst: [], cut: [], b: box() }); return q }
      for (const a of atoms) {
        const lo = a.b[ax], hi = a.b[ax + 3], c = layer((lo + hi) / 2); let l0 = layer(lo), l1 = layer(hi); const e0 = Math.max(lo, c ? at[c - 1] : -1e9), e1 = Math.min(hi, c < at.length ? at[c] : 1e9)
        if (!a.tri) { const q = of(c, a); q.inst.push(a.i); join(q.b, a.b); continue } if (l0 === l1 || (e1 - e0) > (hi - lo) * .84) { const q = of(c, a); for (const t of a.tri) q.tri.push(t); join(q.b, a.b); continue }
        const S = [], T = a.tri, p = a.pos; for (let i = 0; i < T.length; i += 3) { const x = p[T[i] * 3 + ax], y = p[T[i + 1] * 3 + ax], z = p[T[i + 2] * 3 + ax], u = layer(Math.min(x, y, z)), w = layer(Math.max(x, y, z)); if (u === w) { const q = of(u, a); q.tri.push(T[i], T[i + 1], T[i + 2]); for (let k = 0; k < 3; k++) { const j = T[i + k] * 3; grow(q.b, p[j], p[j + 1], p[j + 2]) } } else S.push(T[i], T[i + 1], T[i + 2]); if (!(i % 12288) && !await breathe()) return false }
        clip(S, ax, { pos: p, at }, (l, A, i, poly) => { const q = of(l, a); for (let k = 1; k + 1 < poly.length; k++) for (const v of [poly[0], poly[k], poly[k + 1]]) { q.cut.push(A[i], A[i + 1], A[i + 2], v[0], v[1], v[2]); const [r, s, t] = [A[i] * 3, A[i + 1] * 3, A[i + 2] * 3]; grow(q.b, p[r] * v[0] + p[s] * v[1] + p[t] * v[2], p[r + 1] * v[0] + p[s + 1] * v[1] + p[t + 1] * v[2], p[r + 2] * v[0] + p[s + 2] * v[1] + p[t + 2] * v[2]) } }); if (!await breathe()) return false
      }
      const list = []; for (const g of G) { if (!g.size) continue; const L = { g: new THREE.Group(), meshes: [], b: box(), off: 0 }; for (const q of g.values()) { join(L.b, q.b); this.build(L, q); if (!await breathe()) return this.trash([L, ...list]), false } list.push(L) }
      if (list.length < 2) { this.trash(list); return false }
      const root = this.root = new THREE.Group(); list.forEach((l, i) => { l.i = i; for (const m of l.meshes) m.userData.l = l; root.add(l.g) }); model.root.add(root); Object.assign(this, { on: true, model, part, list, ax, B, objs, k: 0, solo: false }); this.gap = ax === 1 ? Math.max(Z[1] * .3, flat * .13) : Z[ax] * .16
      this.px = []; const idm = objs.flatMap(o => o.proxies)[0]?.material; if (idm) for (const l of list) for (const q of l.meshes) { let p; if (q.isInstancedMesh) { p = new THREE.InstancedMesh(q.geometry, idm, 0); p.instanceMatrix = q.instanceMatrix; p.count = q.count; p.boundingSphere = q.boundingSphere } else p = new THREE.Mesh(q.geometry, idm); p.matrixAutoUpdate = p.matrixWorldAutoUpdate = false; p.matrixWorld = q.matrixWorld; model.proxy.add(p); this.px.push(p) }
      for (const o of objs) o.sp.visible = false; this.ride(model, B, Z); this.stage.shadowDirty = 2; return true
    } finally { if (live()) this.busy = false }
  }
  build(L, { a, tri, inst, cut, b }) {
    const { m, W } = a, inv = W.clone().invert(), add = q => { q.matrix.copy(W); q.matrixAutoUpdate = false; q.castShadow = m.castShadow; q.receiveShadow = m.receiveShadow; q.renderOrder = m.renderOrder; L.g.add(q); L.meshes.push(q) }, B = new THREE.Box3(V(b[0], b[1], b[2]), V(b[3], b[4], b[5])).applyMatrix4(inv), sp = B.getBoundingSphere(new THREE.Sphere()), M = new THREE.Matrix4()
    if (inst.length) { const q = new THREE.InstancedMesh(m.geometry, m.material, inst.length); inst.forEach((i, k) => { m.getMatrixAt(i, M); q.setMatrixAt(k, M) }); q.boundingBox = B; q.boundingSphere = sp; add(q) }
    if (tri.length) { const g = new THREE.BufferGeometry(); for (const k in m.geometry.attributes) g.setAttribute(k, m.geometry.attributes[k]); g.setIndex(new THREE.BufferAttribute(Uint32Array.from(tri), 1)); g.boundingBox = B; g.boundingSphere = sp; const q = new THREE.Mesh(g, m.material); q.userData.share = true; add(q) }
    if (cut.length) { const g = new THREE.BufferGeometry(), n = cut.length / 6; for (const k in m.geometry.attributes) { const s = m.geometry.attributes[k], z = s.itemSize, A = new Float32Array(n * z); for (let i = 0; i < n; i++) { const o = i * 6; for (let c = 0; c < z; c++) A[i * z + c] = s.getComponent(cut[o], c) * cut[o + 3] + s.getComponent(cut[o + 1], c) * cut[o + 4] + s.getComponent(cut[o + 2], c) * cut[o + 5] } g.setAttribute(k, new THREE.BufferAttribute(A, z)) } g.boundingBox = B; g.boundingSphere = sp; const q = new THREE.Mesh(g, m.material); q.userData.own = true; add(q) }
  }
  /** 疊在上面的其他零件，跟著最上層一起抬 */
  ride(model, B, Z) {
    this.up = []; if (this.ax !== 1) return; const v = V(); for (const o of model.objs) { if (o.part === this.part || !o.grp.visible) continue; const p = model.samples(o), b = box(); let k = 0; for (let i = 0; i < p.length; i += 3) { v.set(p[i], p[i + 1], p[i + 2]).applyMatrix4(o.grp.matrix); grow(b, v.x, v.y, v.z); if (v.x > B[0] - Z[0] * .03 && v.x < B[3] + Z[0] * .03 && v.z > B[2] - Z[2] * .03 && v.z < B[5] + Z[2] * .03) k++ } if (b[1] > B[4] - Z[1] * .22 && k > p.length / 3 * .7) this.up.push(o) }
  }
  want(i, k = this.k) { return Math.max(0, k - (this.n - 1 - i)) * this.gap }
  to(k) { this.k = clamp(k, 0, this.n - 1); this.awake = true }
  /** 只看這個零件：旁邊的先收起來 */
  alone(v) { this.solo = v; const m = this.model; m.solo = v ? this.part : null; for (const o of m.objs) m.seat(o); this.stage.shadowDirty = 2 }
  tick(dt) {
    if (!this.on || !this.awake) return false; let go = false; const k = this.reduce ? 1 : 1 - Math.exp(-dt * 5.2)
    for (const l of this.list) { const w = this.want(l.i), d = w - l.off; if (Math.abs(d) > this.gap * .002) { l.off += d * k; go = true } else l.off = w; l.g.position.setComponent(this.ax, l.off) } const t = this.list[this.n - 1].off; for (const o of this.up) { o.ride = t; this.model.seat(o) } this.awake = go; this.stage.shadowDirty = 1; return true
  }
  /** 從 cam 的位置看，這個零件有多少比例沒被旁邊擋住 */
  seen(model, part, pose) {
    const S = this.stage, c = S.cam, r = S.r, w = 160, h = 90, rt = this.rt ??= new THREE.WebGLRenderTarget(w, h), P = model.parts.get(part), buf = new Uint8Array(w * h * 4), p0 = c.position.clone(), q0 = c.quaternion.clone(); if (!P) return 1
    const count = () => { r.setRenderTarget(rt); r.setClearColor(0, 0); r.clear(); r.render(S.pickScene, c); r.readRenderTargetPixels(rt, 0, 0, w, h, buf); r.setRenderTarget(null); let n = 0; for (let i = 0; i < buf.length; i += 4) if (buf[i + 2] && buf[i] === (P.id & 255) && buf[i + 1] === (P.id >> 8 & 255)) n++; return n }
    c.position.copy(pose.t).addScaledVector(pose.d, pose.r); c.lookAt(pose.t); c.updateMatrixWorld(); model.root.updateMatrixWorld(true); model.syncProxy(); const a = count(), hid = []; for (const o of model.objs) if (o.part !== part) for (const q of o.proxies) if (q.visible) { q.visible = false; hid.push(q) } const b = count(); for (const q of hid) q.visible = true; c.position.copy(p0); c.quaternion.copy(q0); c.updateMatrixWorld(); return b ? a / b : 1
  }
  /** 給自動取景用：打開到第 k 層時的外框 */
  *points(e, cut, dx = 0) { for (const l of this.list) { const w = this.want(l.i), b = l.b; for (let i = 0; i < 8; i++) { const p = [i & 1 ? b[3] : b[0], i & 2 ? b[4] : b[1], i & 4 ? b[5] : b[2]]; p[this.ax] += w; yield [p[0] + dx, p[1], p[2]] } } }
  trash(list) { for (const l of list) for (const q of l.meshes) { if (q.userData.share) { for (const k in q.geometry.attributes) q.geometry.deleteAttribute(k); q.geometry.dispose() } else if (q.userData.own) q.geometry.dispose(); else q.dispose() } }
  close() { this.job++; this.busy = false; if (!this.on) return; this.on = false; this.model.root.remove(this.root); for (const p of this.px) this.model.proxy.remove(p); this.px = []; this.trash(this.list); this.list = []; for (const o of this.objs) o.sp.visible = true; for (const o of this.up) o.ride = 0; this.model.solo = null; for (const o of this.model.objs) this.model.seat(o); this.stage.shadowDirty = 2 }
}
/** 兩個頁面共用的操作：h = { model, part, expose, pose, fly, ui, put } */
export class LayerCtl {
  constructor(L, h) { this.L = L; this.h = h }
  async run(c) {
    const L = this.L, h = this.h; if (L.busy) return; const m = h.model(), p = h.part(); if (!m || !p) return
    if (c === 'open') {
      h.expose(p); const job = L.open(m, p, h.ready); h.ui(); const ok = await job; if (h.model() !== m || h.part() !== p) return void L.close(); if (!ok) { this.none = `${m.code}.${p}`; return void h.ui() }
      L.to(1); const v = h.pose(); for (const o of L.objs) o.sp.visible = true; const px = L.px.map(q => q.visible); L.px.forEach(q => q.visible = false); const seen = L.seen(m, p, v); for (const o of L.objs) o.sp.visible = false; L.px.forEach((q, i) => q.visible = px[i]); if (seen < .5) { L.stage.ghost(); L.alone(true) }
    } else if (!L.on) return; else if (c === 'close') { if (L.solo) L.stage.ghost(); L.close() } else if (c === 'solo') { L.stage.ghost(); L.alone(!L.solo) } else L.to(c === '+' ? L.k + 1 : c === '-' ? L.k - 1 : c === 'next' ? (L.k < L.n - 1 ? L.k + 1 : 0) : +c === L.k ? L.k - 1 : +c)
    h.put(); h.ui(); if (L.on && c !== 'solo') h.fly(h.pose()); if (c === 'close') h.back?.()
  }
  /** 點模型：第一下打開，之後一下一層，開完再點就合起來 */
  tap() { return this.run(this.L.on ? 'next' : 'open') }
  off() { if (!this.L.on && !this.L.busy) return; if (this.L.solo) this.L.stage.ghost(); this.L.close() }
  get key() { const L = this.L; return L.on ? `L${L.k}${L.solo}` : L.busy ? 'Lb' : this.none ?? '' }
  /** 說明欄裡的操作區 */
  card() {
    const L = this.L, m = this.h.model(), p = this.h.part(); if (this.none === `${m?.code}.${p}`) return ''
    if (!L.on) return `<button class="how2" data-lay="open"${L.busy ? ' disabled' : ''}><b>${L.busy ? '正在分層' : '一層一層打開'}</b><span>${L.busy ? '很快就好' : '直接點模型也可以，點一下開一層'}</span></button>`
    const k = L.k, n = L.n - 1; return `<div class="lays"><p><b>${k === n ? '全部打開了' : k ? `打開了 ${k} 層` : '現在是蓋著的'}</b><span>${k === n ? '再點一下模型就會合起來' : '點模型，再開一層'}</span></p><ol>${Array.from({ length: n }, (_, i) => `<li><button data-lay="${i + 1}" class="${i < k ? 'on' : ''}" aria-label="打開到第 ${i + 1} 層">${i + 1}</button></li>`).join('')}</ol><div><button data-lay="-"${k ? '' : ' disabled'}>蓋回一層</button><button data-lay="+"${k < n ? '' : ' disabled'}>再開一層</button><button data-lay="solo" aria-pressed="${L.solo}">只看這個零件</button><button data-lay="close">合起來</button></div></div>`
  }
}
