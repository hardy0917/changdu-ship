import * as THREE from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'

MeshoptDecoder.useWorkers?.(Math.min(4, Math.max(1, (navigator.hardwareConcurrency ?? 4) - 2)))
const gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
export const b2t = (p, v = new THREE.Vector3()) => v.set(p[0], p[2], -p[1])      // Blender → three
const ss = x => (x = Math.min(1, Math.max(0, x)), x * x * (3 - 2 * x))
const CAMDIR = new THREE.Vector3(.12, .62, .78).normalize()

async function fetchBuf(url, onBytes) {
  const r = await fetch(url); if (!r.ok || /html/.test(r.headers.get('content-type') ?? '')) throw new Error(`找不到模型檔 ${url.split('/').pop().split('?')[0]}`)
  const rd = r.body.getReader(), parts = []; let n = 0
  for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; onBytes?.(value.length) }
  const out = new Uint8Array(n); let o = 0; for (const p of parts) { out.set(p, o); o += p.length } return out.buffer
}

/** 一個艙段或特寫：載入 ext / int / all，管理拆解、剖面、自轉 */
export class Model {
  static soft = false; static nextId = 1; static byId = new Map()
  constructor(code, meta, mats, base) {
    Object.assign(this, { code, meta, mats, base }); this.root = new THREE.Group(); this.root.name = code; this.root.matrixAutoUpdate = false; this.objs = []; this.loaded = {}; this.explode = -1; this.cut = null; this.ck = 0; this.angle = 0
    this.proxy = new THREE.Group(); this.parts = new Map(); if (meta.materials) mats.add(meta.materials)
  }
  size(groups) { return groups.reduce((s, g) => s + (this.loaded[g] ? 0 : (this.meta.files[g]?.size ?? 0) + (this.meta.files[g]?.inst ?? 0)), 0) }
  load(groups, onBytes) { return Promise.all(groups.filter(g => this.meta.files[g]).map(g => this.loaded[g] ??= this.loadGroup(g, onBytes))) }
  async loadGroup(g, onBytes) {
    this.loading = (this.loading ?? 0) + 1; try { return await this.fetchGroup(g, onBytes) } finally { this.loading-- }
  }
  async fetchGroup(g, onBytes) {
    const f = this.meta.files[g], u = `${this.base}models/${this.code}_${g}`
    const [buf, ib] = await Promise.all([fetchBuf(`${u}.glb?v=${f.v}`, onBytes), f.inst ? fetchBuf(`${u}.inst.bin?v=${f.v}`, onBytes) : null])
    const { scene } = await gltf.parseAsync(buf, ''); const inst = ib && new Float32Array(ib)
    let t = performance.now(); for (const n of [...scene.children]) { this.addNode(n, inst); if (performance.now() - t > 7) { await new Promise(r => setTimeout(r)); t = performance.now() } }
    this.explode = -1; this.cut = null; this.ready = true; this.anchors = null; return this
  }
  addNode(n, inst) {
    const e = n.userData; if (!e.part) return
    const grp = new THREE.Group(), sp = new THREE.Group(); grp.visible = false; grp.add(sp); grp.matrixAutoUpdate = sp.matrixAutoUpdate = false; n.updateMatrix()
    const o = { grp, sp, part: e.part, ex: e.ex ? b2t(e.ex) : null, t0: e.t0 ?? 0, t1: e.t1 ?? 1, cut: !!e.cut, spin: e.spin ?? 0, ext: !!e.ext, meshes: [], proxies: [], name: n.name }
    const src = n.isMesh ? [n] : n.children.filter(c => c.isMesh)
    for (const m of src) {
      if (m !== n) m.updateMatrix(); const local = m === n ? n.matrix.clone() : n.matrix.clone().multiply(m.matrix), mat = this.mats.get(m.material.name); let q
      if (e.inst_n) {
        q = new THREE.InstancedMesh(m.geometry, mat, e.inst_n); const P = new THREE.Vector3(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), M = new THREE.Matrix4()
        for (let i = 0, k = e.inst_off * 10; i < e.inst_n; i++, k += 10) { P.fromArray(inst, k); Q.fromArray(inst, k + 3); S.fromArray(inst, k + 7); q.setMatrixAt(i, M.compose(P, Q, S).multiply(local)) }
        q.computeBoundingSphere(); q.userData.piv = new THREE.Vector3().applyMatrix4(local.clone().invert())      // 實例底座中心 (建造動畫從這裡長出來)
      } else { q = new THREE.Mesh(m.geometry, mat); local.decompose(q.position, q.quaternion, q.scale) }
      const glow = mat.userData.glow, clear = mat.userData.clear; q.castShadow = !glow && !clear; q.receiveShadow = !glow; if (clear) q.renderOrder = glow ? 3 : 2
      q.updateMatrix(); q.matrixAutoUpdate = false; sp.add(q); o.meshes.push(q)
    }
    this.root.add(grp); this.objs.push(o); if (!this.parts.has(o.part)) { this.parts.set(o.part, { id: Model.nextId++, objs: [], model: this, part: o.part }); Model.byId.set(this.parts.get(o.part).id, this.parts.get(o.part)) }
    const P = this.parts.get(o.part); P.objs.push(o)
    for (const q of o.meshes) {   // 點選用 ID 代理，共用幾何與矩陣
      if (q.material.name === 'field') continue
      const c = idMaterial(P.id); let p
      if (q.isInstancedMesh) { p = new THREE.InstancedMesh(q.geometry, c, 0); p.instanceMatrix = q.instanceMatrix; p.count = q.count; p.boundingSphere = q.boundingSphere } else p = new THREE.Mesh(q.geometry, c)
      p.matrixAutoUpdate = false; p.matrixWorldAutoUpdate = false; p.matrixWorld = q.matrixWorld; p.userData.o = o; this.proxy.add(p); o.proxies.push(p)
    }
  }
  /** 拆解 e 0..1、剖面 cut、inside=false 只顯示外殼 */
  pose(e, cut, angle, inside = true) {
    let ch = false; if (Model.soft && this.ck > 0 && !cut) inside = true      // 外殼還沒蓋回去之前，裡面要留著
    if (inside !== this.inside) { this.inside = inside; this.redo = true }
    if (cut !== this.cut) { if (this.cut === null) this.redo = true; this.cut = cut; if (!Model.soft) this.ck = cut ? 1 : 0; this.redo = true }
    if (Math.abs(e - this.explode) > 1e-5) { this.explode = e; this.redo = true }
    if (this.redo) { this.redo = false; ch = true; this.order(); for (const o of this.objs) this.seat(o) }
    if (angle !== this.angle) { this.angle = angle; for (const o of this.objs) if (o.spin) { o.sp.rotation.x = angle * o.spin; o.sp.updateMatrix() } }
    return ch
  }
  /** 剖面不是瞬間消失：外殼由外到內一層一層滑開 (ck 0 蓋著、1 全開) */
  tick(dt) { const g = this.cut ? 1 : 0; if (this.ck === g) return false; const d = dt / (this.layers > 1 ? 1.5 : 1); this.ck = g ? Math.min(1, this.ck + d) : Math.max(0, this.ck - d); for (const o of this.objs) if (o.cut) this.seat(o); if (this.ck === 0) this.redo = true; return true }
  /** 直接跳到定位，給藍圖和建造過程用 */
  snap() { if (!this.objs.length) return; this.order(); this.ck = this.cut ? 1 : 0; for (const o of this.objs) this.seat(o) }
  order() {
    if (this._on === this.objs.length) return; this._on = this.objs.length; const L = this.objs.filter(o => o.cut), T = [...new Set(L.map(o => +o.t0.toFixed(3)))].sort((a, b) => a - b); this.layers = T.length
    for (const o of L) { const p = this.samples(o), b = new THREE.Box3(), v = new THREE.Vector3(); for (let i = 0; i < p.length; i += 3) b.expandByPoint(v.set(p[i], p[i + 1], p[i + 2])); o.c = b.getCenter(new THREE.Vector3()); o.out = (o.ex?.lengthSq() ? o.ex.clone() : o.c.clone()).normalize().multiplyScalar(b.getSize(v).length() * .16); o.ord = T.length > 1 ? T.indexOf(+o.t0.toFixed(3)) / (T.length - 1) : 0 }
  }
  seat(o) {
    const k = o.ex ? ss((this.explode - o.t0) / Math.max(1e-6, o.t1 - o.t0)) : 0, g = o.grp; if (o.ex) g.position.copy(o.ex).multiplyScalar(k); else g.position.set(0, 0, 0); if (o.ride) g.position.y += o.ride; let s = 1, vis = (this.inside || o.ext) && (!this.solo || o.part === this.solo)
    if (o.cut && o.c && this.ck > 0) { const q = Math.min(1, Math.max(0, this.ck * 1.7 - o.ord * .7)); if (q >= 1) vis = false; else if (q > 0) { s = 1 - ss((q - .35) / .65); g.position.addScaledVector(o.out, 1 - (1 - q) ** 2).addScaledVector(o.c, 1 - s) } } if (s < .002) vis = false
    g.scale.setScalar(Math.max(s, .002)); g.visible = vis; g.updateMatrix()
  }
  /** 取樣點 (未拆解座標)，給自動取景用 */
  samples(o) {
    if (o.pts) return o.pts; const v = new THREE.Vector3(), M = new THREE.Matrix4(), out = []
    for (const m of o.meshes) { const a = m.geometry.attributes.position, N = m.isInstancedMesh ? m.count : a.count, st = Math.max(1, Math.floor(N / 70)); if (!m.isInstancedMesh) m.updateMatrix(); for (let i = 0; i < N; i += st) { if (m.isInstancedMesh) { m.getMatrixAt(i, M); v.setFromMatrixPosition(M) } else v.fromBufferAttribute(a, i).applyMatrix4(m.matrix); out.push(v.x, v.y, v.z) } }
    return o.pts = out
  }
  /** 指定拆解度下所有可見零件的取樣點 */
  *points(e, cut, dx = 0) { for (const o of this.objs) { if (cut && o.cut) continue; const k = o.ex ? ss((e - o.t0) / Math.max(1e-6, o.t1 - o.t0)) : 0, x = dx + (o.ex?.x ?? 0) * k, y = (o.ex?.y ?? 0) * k, z = (o.ex?.z ?? 0) * k, p = this.samples(o); for (let i = 0; i < p.length; i += 3) yield [p[i] + x, p[i + 1] + y, p[i + 2] + z] } }
  moveTo(x) { this.root.position.x = x; this.root.updateMatrix() }
  syncProxy() { this.proxy.visible = this.root.visible; for (const o of this.objs) for (const p of o.proxies) p.visible = o.grp.visible && o.sp.visible }
  /** 每個零件的標籤錨點：挑面向鏡頭、看得到的表面點 */
  buildAnchors() {
    this.anchors = {}; const v = new THREE.Vector3(), M = new THREE.Matrix4(), c = new THREE.Vector3()
    let seed = 0
    for (const [id, P] of this.parts) {
      const g = this.meta.anchors?.[id], res = {}; seed += .381966
      for (const mode of ['all', 'keep']) {
        const objs = P.objs.filter(o => mode === 'all' || !o.cut); if (!objs.length) continue
        const pts = []
        for (const o of objs) for (const m of o.meshes) {
          const a = m.geometry.attributes.position, N = m.isInstancedMesh ? m.count : a.count, st = Math.max(1, Math.floor(N / 90))
          for (let i = 0; i < N; i += st) { if (m.isInstancedMesh) { m.getMatrixAt(i, M); v.setFromMatrixPosition(M) } else v.fromBufferAttribute(a, i).applyMatrix4(m.matrix.compose(m.position, m.quaternion, m.scale)); pts.push([v.x, v.y, v.z, o]) }
        }
        if (g) { b2t(g, v); let o = pts[0][3], bd = Infinity; for (const p of pts) { const d = (p[0] - v.x) ** 2 + (p[1] - v.y) ** 2 + (p[2] - v.z) ** 2; if (d < bd) { bd = d; o = p[3] } } res[mode] = { p: v.clone(), o }; continue }
        let lo = Infinity, hi = -Infinity; for (const p of pts) { lo = Math.min(lo, p[0]); hi = Math.max(hi, p[0]) }
        const tx = lo + (hi - lo) * (.2 + .6 * (seed % 1)), w = hi - lo + 1e-3; let b = -Infinity, s = 0; for (const p of pts) s = Math.max(s, Math.hypot(p[1], p[2])); s += 1e-3
        let best = pts[0]; for (const p of pts) { const q = (p[1] * CAMDIR.y + p[2] * CAMDIR.z) / s - Math.abs(p[0] - tx) / w * 1.2; if (q > b) { b = q; best = p } }
        res[mode] = { p: new THREE.Vector3(best[0], best[1], best[2]), o: best[3] }
      }
      res.ext = P.objs.some(o => o.ext); this.anchors[id] = res
    }
  }
  anchor(id, out) {
    if (this.solo && id !== this.solo) return null
    if (!this.anchors) this.buildAnchors(); const a = this.anchors[id]; if (!a) return null; const q = (this.cut ? a.keep : a.all) ?? a.keep ?? a.all; if (!q) return null
    out.copy(q.p); if (q.o.spin && this.angle) out.applyAxisAngle(X, this.angle * q.o.spin); return out.add(q.o.grp.position).add(this.root.position)
  }
}
const X = new THREE.Vector3(1, 0, 0), idc = new Map()
function idMaterial(id) {
  if (!idc.has(id)) idc.set(id, new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { id: { value: new THREE.Vector3((id & 255) / 255, ((id >> 8) & 255) / 255, 1) } },
    vertexShader: 'void main(){ vec4 p=vec4(position,1.);\n#ifdef USE_INSTANCING\np=instanceMatrix*p;\n#endif\ngl_Position=projectionMatrix*modelViewMatrix*p; }', fragmentShader: 'uniform vec3 id; void main(){ gl_FragColor=vec4(id,1.); }' }))
  return idc.get(id)
}
