import * as THREE from 'three'
import { Model } from './model.js'
import { MODULES, TUNE, CFG, STAGES, STEPS } from './ship.js'

const POS = Object.fromEntries(MODULES.map(m => [m.id, m])), IDS = MODULES.map(m => m.id), SHIP = IDS.filter(i => i !== CFG.axis)
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = x => (x = clamp(x), x * x * (3 - 2 * x)), lerp = (a, b, k) => a + (b - a) * k
const V = (x, y, z) => new THREE.Vector3(x, z, -y)      // Blender → three
const rnd = (() => { let s = 7; return () => (s = (s * 16807) % 2147483647) / 2147483647 })()
const MODE = { x: 0, mid: 1, a: 2, out: 3, in: 4, grow: 5, fly: 6 }

/** 一片片出現的著色器：依掃描方向給每一格一個門檻，剛裝上的地方會發燙 */
const HEAD = `uniform vec4 bU; uniform vec4 bV; varying vec3 vBP;
float bh(vec3 p){ p=fract(p*.1031+.17); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float bth(vec3 b){ float r=length(b.yz), a=fract(atan(b.z,b.y)*.1591549+.31), q; int m=int(bU.y+.5);
 if(m==0) q=(b.x-bU.z)/(bU.w-bU.z); else if(m==1) q=abs(b.x-bU.z)/bU.w; else if(m==2) q=a; else if(m==3) q=(r-bU.z)/(bU.w-bU.z); else if(m==4) q=1.-(r-bU.z)/(bU.w-bU.z); else if(m==5) q=bh(floor(b*.11))*.55+bh(floor(b*1.7))*.45; else q=bh(floor(b*.9));
 if(m!=5&&m!=6) q=clamp(q,0.,1.)*.86+.12*bh(floor(vec3(b.x/bV.x+.01,a*6.2831853*bV.y/bV.x,r/bV.x*.4))); return q*.985+.002; }`
function patch(mat, U) {
  const o = mat.onBeforeCompile, key = mat.userData.bkey
  mat.onBeforeCompile = (s, r) => {
    o.call(mat, s, r); Object.assign(s.uniforms, U)
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform mat4 bL; uniform vec3 bP;\n' + HEAD).replace('#include <begin_vertex>', `#include <begin_vertex>
      #ifdef USE_INSTANCING
        vBP=(instanceMatrix*vec4(bP,1.)).xyz; transformed=bP+(transformed-bP)*smoothstep(0.,.05,bU.x-bth(vBP));
      #else
        vBP=(bL*vec4(position,1.)).xyz;
      #endif`)
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + HEAD).replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nfloat bA=bU.x-bth(vBP); if(bA<0.) discard;')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=vec3(3.4,.95,.2)*bV.z*(exp(-bA*30.)*(.55+.45*bh(floor(vBP*5.)))+.0);')
  }
  mat.customProgramCacheKey = () => `build|${key}`; return mat
}

export { POS, SHIP, clamp, ss, lerp, V, rnd }
export class Build {
  constructor({ stage, models, mats, man, base }) {
    Object.assign(this, { stage, models, mats, man, base, on: false, code: null, T: 0, front: [], play: false, speed: 1, now: 0, cutK: {}, cam: true }); this.X = new Model(CFG.yard, man[CFG.yard], mats, base)
    this.yard = new THREE.Group(); this.yard.visible = false; stage.scene.add(this.yard); this.yard.add(this.X.root)
  }
  get stages() { return this.code ? STEPS[this.code] : STAGES }
  get idx() { return Math.min(this.stages.length - 1, Math.floor(this.T + 1e-6)) }
  get stageNow() { return this.stages[this.idx] }
  get secs() { return this.code ? 7.5 : this.stageNow.t }
  /** 這一步要用到的艙段 */
  needs(i = this.idx) { return this.code ? [this.code] : [...new Set((STAGES[i]?.do ?? []).map(d => d[0]).filter(m => m !== 'spine'))] }
  loadYard(cb) { return this.X.load(['ext'], cb).then(() => this.rig()) }

  // ---------------------------------------------------------- 排程
  bounds(objs, model) {
    let x0 = 1e9, x1 = -1e9, r0 = 1e9, r1 = 0; for (const o of objs) { const p = model.samples(o); for (let i = 0; i < p.length; i += 3) { const r = Math.hypot(p[i + 1], p[i + 2]); x0 = Math.min(x0, p[i]); x1 = Math.max(x1, p[i]); r0 = Math.min(r0, r); r1 = Math.max(r1, r) } } return { x0, x1: Math.max(x1, x0 + .1), r0, r1: Math.max(r1, r0 + .1) }
  }
  /** 把模型的物件依步驟分組；g = {model, objs, step, fx, 界線} */
  groups(code) {
    const m = this.models[code]; if (!m?.ready) return []; if (m._bg?.n === m.objs.length) return m._bg; const st = STEPS[code], by = st.map(() => []), sk = []
    for (const o of m.objs) { let k = st.findIndex(s => s.p.some(q => { const [a, b] = q.split(':'); return a === o.part && (!b || o.name.startsWith(b)) })); if (k < 0) k = st.length - 1; (o.part === 'spine' || o.part === 'collar' ? sk : by[k]).push(o) }
    const out = by.map((objs, i) => ({ m, code, objs, step: i, fx: st[i].fx, hot: st[i].fx === 'grow' || /ground|water|climate|lake|ice|plasma|fuel|hole|disc|jet|mix|plume|hydrogen|land|ocean|star|dwarf|beam|field|human|stream/.test(st[i].p.join()) ? 0 : 1, ...(objs.length ? this.bounds(objs, m) : {}) })).filter(g => g.objs.length); for (const g of out) if (g.fx === 'mid') { const c = (g.x0 + g.x1) / 2; g.x1 = (g.x1 - g.x0) / 2; g.x0 = c }
    if (sk.length) out.push({ m, code, objs: sk, step: 0, fx: 'x', hot: 1, skin: true, ...this.bounds(sk, m) }); out.n = m.objs.length; return m._bg = out
  }
  /** 算出每一組在目前時間軸上的起訖 */
  plan() {
    const n = SHIP.reduce((s, c) => s + (this.models[c]?.objs.length ?? 0), 0) + '|' + this.code; if (this._pn === n) return this.P; this._pn = n; const P = this.P = [], put = (g, a, b, o) => P.push({ ...g, a, b, ...o })
    if (this.code) { for (const g of this.groups(this.code)) put(g, g.step + (g.skin ? .02 : .06), g.step + (g.skin ? .5 : .8)); return P }
    for (const c of SHIP) for (const g of this.groups(c)) {
      if (g.skin) { const x0 = this.models[c].x0; put(g, ...CFG.sweep, { fx: 'mid', x0: -x0, x1: 250, sweep: 1 }); continue }
      let a = null; STAGES.forEach((s, i) => { for (const [m, s0, s1, t0 = 0, t1 = 1] of s.do ?? []) if (m === c && g.step >= s0 && g.step < s1 && !a) { const w = (t1 - t0) / (s1 - s0), k = t0 + (g.step - s0) * w; a = [i + .05 + k * .82, i + .05 + Math.min(t1, k + w * 1.12) * .82] } })
      if (a) put(g, ...a)
    }
    return P
  }
  // ---------------------------------------------------------- 物件狀態
  /** 換上會「長出來」的材質；p 到 1 就換回原本的 */
  dress(o, g, p) {
    for (const q of o.meshes) {
      const D = q.userData; D.mat ??= q.material; if (D.mat.isShaderMaterial) { q.visible = p > .45; continue }
      if (p >= 1) { if (q.material !== D.mat) { q.material = D.mat; q.customDepthMaterial = undefined } continue }
      if (!D.bm) {
        const U = D.bu = { bU: { value: new THREE.Vector4() }, bV: { value: new THREE.Vector4() }, bL: { value: q.matrix.clone() }, bP: { value: D.piv ?? new THREE.Vector3() } }, src = D.mat, c = src.clone(), dp = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide })
        c.onBeforeCompile = src.onBeforeCompile; c.userData = { ...src.userData, bkey: src.customProgramCacheKey() }; c.name = src.name; D.bm = patch(c, U); dp.userData.bkey = 'd'; D.bd = patch(dp, U)
      }
      if (q.material !== D.bm) { q.material = D.bm; q.customDepthMaterial = D.bd }
      const M = MODE[g.fx], cell = clamp((g.fx === 'x' ? g.x1 - g.x0 : g.r1) / 11, .5, 4); D.bu.bU.value.set(p, M, M <= 1 ? g.x0 : g.r0, M <= 1 ? g.x1 : g.r1); D.bu.bV.value.set(cell, g.r1 ?? 20, g.hot, 0)
    }
  }
  pose(o, g, p, cutK, inside) {
    const e = o.cut ? Math.min(p, 1 - cutK) : p, vis = e > 0 && (inside || o.ext); if (o.grp.visible !== vis) { o.grp.visible = vis; this.ch = true } if (!vis) return
    const f = g.fx === 'fly' && o.ex && !this.noFly; const k = f ? 1 - ss((p - .12) / .8) : 0; if (f || o._mv) { o._mv = k > 0; o.grp.position.set(0, 0, 0); if (k > 0) o.grp.position.copy(o.ex).multiplyScalar(k * .8); o.grp.updateMatrix(); this.ch = true }
    this.dress(o, g, f && p < 1 && !(o.cut && cutK > 0) ? Math.min(1, p / .22) : e); if (e < 1) this.ch = true
  }
  apply(dt) {
    const T = this.T, st = this.stageNow, act = new Set(this.needs()), last = this.code && T > this.stages.length - .1; this.ch = false; this.front = []
    for (const c of this.code ? [this.code] : SHIP) { const to = this.code ? (last ? 0 : 1) : st.cut?.includes(c) ? 1 : 0, k = this.cutK[c] ?? (this.code ? 1 : 0); if (k !== to) { const s = dt / 1.6; this.cutK[c] = Math.abs(to - k) <= s ? to : k + Math.sign(to - k) * s; this.ch = true } else this.cutK[c] = k }
    const seen = new Set()
    for (const g of this.plan()) {
      const p = clamp((T - g.a) / (g.b - g.a)), ck = this.cutK[g.code] ?? 0, inside = !!this.code || this.bare(g.code) || act.has(g.code) || ck > 0 || (p > 0 && p < 1); g.p = p; seen.add(g.m)
      if (p > 0 && p < 1) this.front.push(g)
      for (const o of g.objs) this.pose(o, g, p, ck, inside)
    }
    for (const m of seen) { m.cut = (this.cutK[m.code] ?? 0) > .5; const a = this.spin(m.code); if (a !== m.angle) { m.angle = a; for (const o of m.objs) if (o.spin) { o.sp.rotation.x = a * o.spin; o.sp.updateMatrix() } this.sp = true } }
    if (!this.code) this.scene(dt); this.sparks(dt); return this.ch
  }
  /** 還沒封殼、裡面看得到的艙段 */
  bare() { return false }
  spin(c) { return CFG.spinB.includes(c) ? this.angB ?? 0 : this.angA ?? 0 }
  // ---------------------------------------------------------- 船場
  copy(name) { const o = this.X.objs.find(q => q.name.startsWith(name)), g = new THREE.Group(); for (const q of o.meshes) { const m = new THREE.Mesh(q.geometry, q.material); m.matrixAutoUpdate = false; m.matrix.copy(q.matrix); m.castShadow = q.castShadow; m.receiveShadow = q.receiveShadow; g.add(m) } return g }
  swarm(name, n) { const o = this.X.objs.find(q => q.name.startsWith(name)); return o.meshes.map(q => { const m = new THREE.InstancedMesh(q.geometry, q.material, n); m.userData.l = q.matrix.clone(); m.frustumCulled = false; this.yard.add(m); return m }) }
  rig() {
    if (this.ob) return; const by = this.ob = {}; for (const o of this.X.objs) { by[o.name.replace(/[._]?\d+$/, '')] = o; o.grp.visible = /^(rails|ribs|lamps|arms|asteroid|iceball|smelter)/.test(o.name) }
    for (const o of this.X.objs) if (o.grp.visible) o.grp.matrixAutoUpdate = true
    this.G = [0, 1, 2].map(i => { const g = new THREE.Group(); g.add(this.copy('gantry')); g.userData = { x: [-150, 0, 150][i], b: [20, 55, 90, 125, 160].map((a, k) => { const h = new THREE.Group(), b = this.copy('boom'); h.add(b); g.add(h); return { h, b, a, r: 50, k: k + i * 5 } }) }; this.yard.add(g); return g })
    this.W = [[-70, 70, 6], [55, 70, 6], [150, 70, 6]].map(p => { const w = this.copy('wheel'); w.position.copy(V(...p)); this.yard.add(w); return w })
    this.tug = this.swarm('tug', 72); this.tan = this.swarm('tanker', 12); this.tugs = Array.from({ length: 72 }, (_, i) => ({ ph: rnd(), v: .035 + rnd() * .03, o: new THREE.Vector3(rnd() - .5, rnd() - .5, rnd() - .5), t: new THREE.Vector3(), s: 0, i, first: true }))
    this.ghost(); this.plume(); this.initSparks()
    const X = this.X, b = (n, a, z, fx) => { const o = by[n]; return { m: X, code: 'X02', objs: [o], fx, hot: 1, a, b: z, ...this.bounds([o], X) } }; this.Y = [b('smelter', .32, .82, 'out'), b('rails', 1.04, 1.7, 'x'), b('ribs', 1.12, 1.84, 'x'), b('lamps', 1.2, 1.88, 'x'), b('arms', 1.3, 1.9, 'x')]
  }
  /** 還沒蓋的部分先畫成藍圖線 */
  ghost() {
    this.gh = {}; for (const c of SHIP) {
      const m = this.models[c]; if (!m?.ready) continue; const P = [], q = POS[c], seg = (a, b) => P.push(...a, ...b)
      if (c === 'M10') for (const k of [45, 135, 225, 315]) { const a = k * Math.PI / 180, y = Math.cos(a), z = Math.sin(a), A = (x, r) => [x, r * y, r * z], L = [[18, 11], [-4, 78], [-29, 78], [-18, 11]]; L.forEach((p, i) => seg(A(...p), A(...L[(i + 1) % 4]))); seg(A(2, 11), A(-12, 78)) }
      else {
        const N = 9, R = Array(N).fill(0), h = q.len / 2; for (const o of m.objs) if (o.ext) { const s = m.samples(o); for (let i = 0; i < s.length; i += 3) { const k = clamp(Math.round((s[i] + h) / q.len * (N - 1)), 0, N - 1); R[k] = Math.max(R[k], Math.hypot(s[i + 1], s[i + 2])) } }
        const sq = c === 'M07', K = sq ? 4 : 48, off = sq ? Math.PI / 4 : 0, at = (k, a) => [-h + q.len * k / (N - 1), R[k] * Math.cos(a + off), R[k] * Math.sin(a + off)]
        for (let k = 0; k < N; k++) for (let i = 0; i < K; i++) if (k % 2 === 0) seg(at(k, i / K * 2 * Math.PI), at(k, (i + 1) / K * 2 * Math.PI)); for (let i = 0; i < (sq ? 4 : 12); i++) for (let k = 0; k < N - 1; k++) { const a = i / (sq ? 4 : 12) * 2 * Math.PI; seg(at(k, a), at(k + 1, a)) }
      }
      const g = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(P, 3)), l = this.gh[c] = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: '#6fa8e8', transparent: true, opacity: 0, depthWrite: false })); l.position.x = m.x0; l.frustumCulled = false; this.yard.add(l)
    }
  }
  get pp() { return { x: -243, r0: '9.', r1: '17.', len: '300.' } }
  plume() {
    const g = new THREE.CylinderGeometry(1, 1, 1, 40, 40, true).rotateZ(Math.PI / 2).translate(-.5, 0, 0)
    this.pl = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { t: this.mats.time, k: { value: 0 } },
      vertexShader: `varying float u; varying vec3 n,w; void main(){ u=clamp(-position.x,0.,1.); vec3 p=position; float r=${this.pp.r0}+${this.pp.r1}*pow(u,.7); p.yz*=r; p.x*=${this.pp.len}; vec4 m=modelViewMatrix*vec4(p,1.); n=normalMatrix*vec3(0.,position.yz); w=-m.xyz; gl_Position=projectionMatrix*m; }`,
      fragmentShader: 'uniform float t,k; varying float u; varying vec3 n,w; void main(){ float f=pow(abs(dot(normalize(n),normalize(w))),2.2); float s=.72+.28*sin(u*46.-t*26.)*sin(u*17.-t*11.); gl_FragColor=vec4(mix(vec3(1.,.86,1.),vec3(.42,.3,1.),smoothstep(0.,.35,u))*f*s*pow(max(0.,1.-u),1.7)*k,1.); }' })); this.pl.frustumCulled = false; this.pl.position.x = this.pp.x; this.yard.add(this.pl)
  }
  initSparks() {
    const n = 420, g = new THREE.BufferGeometry(); this.sk = { n, p: new Float32Array(n * 3), l: new Float32Array(n), life: Array.from({ length: n }, () => rnd()) }; g.setAttribute('position', new THREE.BufferAttribute(this.sk.p, 3)); g.setAttribute('l', new THREE.BufferAttribute(this.sk.l, 1))
    this.sk.m = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { d: { value: 1 }, z: { value: 3 } }, vertexShader: 'attribute float l; varying float v; uniform float d,z; void main(){ v=l; vec4 m=modelViewMatrix*vec4(position,1.); m.z+=z*.4; gl_PointSize=d*(1.5+4.5*l); gl_Position=projectionMatrix*m; }', fragmentShader: 'varying float v; void main(){ float r=length(gl_PointCoord-.5)*2.; if(r>1.||v<=0.) discard; gl_FragColor=vec4(vec3(3.6,2.3,1.3)*v*pow(1.-r,1.5),1.); }' })); this.sk.m.frustumCulled = false; this.stage.scene.add(this.sk.m)
  }
  sparks(dt) {
    const K = this.sk; if (!K) return; const F = this.front.filter(g => g.hot && g.fx !== 'grow'), run = this.play || this.busy; K.m.material.uniforms.d.value = this.stage.r.getPixelRatio()
    for (let i = 0; i < K.n; i++) {
      if (run) K.life[i] -= dt * (1.6 + (i % 7) * .35); if (K.life[i] <= 0) {
        K.life[i] = 1; K.l[i] = 0; if (F.length) { const g = F[i % F.length], q = (g.p - .06) / .86; for (let t = 0; t < 14; t++) { const o = g.objs[Math.floor(Math.random() * g.objs.length)]; if (!o.grp.visible) continue; const s = g.m.samples(o), k = Math.floor(Math.random() * s.length / 3) * 3, x = s[k], y = s[k + 1], z = s[k + 2], r = Math.hypot(y, z); let a = Math.atan2(z, y) / (2 * Math.PI) + .31; a -= Math.floor(a)
          const u = g.fx === 'x' ? (x - g.x0) / (g.x1 - g.x0) : g.fx === 'mid' ? Math.abs(x - g.x0) / g.x1 : g.fx === 'a' ? a : g.fx === 'out' ? (r - g.r0) / (g.r1 - g.r0) : q; if (Math.abs(u - q) > .05) continue; const e = 1 + .5 / Math.max(2, r); K.p.set([x + o.grp.position.x + g.m.root.position.x, y * e + o.grp.position.y, z * e + o.grp.position.z], i * 3); K.l[i] = 1; break } }
      } else if (K.l[i] > 0) K.l[i] = K.life[i] * (.55 + .45 * Math.random())
    }
    K.m.geometry.attributes.position.needsUpdate = K.m.geometry.attributes.l.needsUpdate = true; K.m.visible = this.on
  }
  /** 船場的東西：小行星、熔煉廠、龍門吊、拖船、補給船 */
  scene(dt) {
    const T = this.T, st = this.stageNow, i = this.idx, f = T - i, O = this.ob, now = this.now += dt, out = i === 13 ? f : 0; if (!O) return
    for (const g of this.Y) { const p = clamp((T - g.a) / (g.b - g.a)); for (const o of g.objs) { const k = g.fx === 'x' && out ? Math.min(p, 1 - ss((out - .1) / .55)) : p; if (o.grp.visible !== k > 0) this.ch = true; o.grp.visible = k > 0; if (k > 0) this.dress(o, g, k); if (k < 1 && k > 0) this.ch = true } if (p > 0 && p < 1) this.front.push(g) }
    const drift = -ss((out - .5) / .5) * 460; O.arms.grp.position.set(0, 0, -16 * ss(out / .16)); this.X.root.position.x = drift; this.X.root.updateMatrix()
    // 小行星越挖越小
    const am = ss(f / .34), A = i > 0 ? 1 : am, B = i > 0 ? 1 : ss((f - .08) / .4), sa = Math.cbrt(lerp(1, .05, clamp((T - .5) / 10.5))), sb = Math.cbrt(lerp(1, .06, clamp((T - 5) / 6.8)))
    for (const [n, p, k, s, r] of [['asteroid', [-36, 98, 44], A, sa, .02], ['iceball', [54, 108, 46], B, sb, -.016]]) for (const o of [O[n], O[n + '_rig']]) { if (!o) continue; o.grp.position.copy(V(...p)).add(V(-52 * (1 - k), 40 * (1 - k), 12 * (1 - k))); o.grp.scale.setScalar(s); o.grp.rotation.set(0, now * r, 0) }
    O.smelter.grp.position.copy(V(6, 94, 48))
    this.W.forEach((w, k) => { w.visible = T > 1.3 + k * .12 && out < .55; w.children.forEach(c => { c.userData.m ??= c.matrix.clone(); c.matrix.makeRotationX(now * .12).multiply(c.userData.m) }) })
    // 龍門吊
    const tg = st.G; this.G.forEach((g, k) => {
      g.visible = T > 1.35 + k * .15 && !(out > .5); const U = g.userData; let x = tg?.[k] ?? U.x, act = null; if (x === 'off') { g.position.z = -260 * ss(out / .5); x = U.x } else g.position.z = 0; const mp = this.front.find(q => q.sweep)?.p ?? (T > 2.8 ? 1 : 0); if (x === 'L') x = -Math.max(6, 236 * mp); if (x === 'R') x = Math.max(6, 236 * mp)
      for (const q of this.front) if (q.code !== 'X02') { const c = q.sweep ? x : POS[q.code].x; if (Math.abs(c - x) < 24) { act = q; if (!q.sweep) { const h = POS[q.code].len / 2; x = c + (q.fx === 'x' ? lerp(-h, h, q.p) : Math.sin(now * .22 + k) * h * .7) } break } }
      const dx = x - U.x; U.x = Math.abs(dx) > 90 && this.jump ? x : U.x + clamp(dx * Math.min(1, dt * 1.6), -70 * dt, 70 * dt); g.position.x = U.x
      const R = act ? (act.skin ? 5 : Math.min(46, act.r1 + 1)) : 47; for (const b of U.b) { const w = act ? 1 : .15; b.r += (R + (act ? 3 * (1 + Math.sin(now * (.9 + b.k * .13) + b.k)) : 2) - b.r) * Math.min(1, dt * 1.8); const a = (b.a + Math.sin(now * (.31 + b.k * .03) + b.k * 2) * 11 * w) * Math.PI / 180; b.h.rotation.x = -a; b.b.position.y = b.r; b.b.position.x = Math.sin(now * .5 + b.k * 1.7) * 1.2 * w }
    }); this.jump = false
    this.fleet(dt, i, f, out)
    for (const c in this.gh) { const g = this.gh[c], P = this.P.filter(q => q.code === c && !q.skin), d = P.reduce((s, q) => s + (q.p > 0 ? 1 : 0), 0) / P.length, k = (T > 1.2 ? 1 : 0) * (1 - Math.min(1, d * 2.2)) * .2; g.material.opacity += (k - g.material.opacity) * Math.min(1, dt * 3); g.visible = g.material.opacity > .004 }
    const fire = i === 12 ? ss((f - .8) / .06) * .5 * (.6 + .4 * Math.sin(now * 9)) : out ? .3 + 3.2 * ss((out - .5) / .3) : 0; this.pl.material.uniforms.k.value = fire; this.pl.visible = fire > .01
  }
  fleet(dt, i, f, out) {
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), p = new THREE.Vector3(), d = new THREE.Vector3(), c = new THREE.Vector3(), X = new THREE.Vector3(1, 0, 0), dep = V(28, 108, 30), F = this.front.filter(g => g.code !== 'X02' || g.fx === 'x'), aim = new THREE.Vector3()
    for (const t of this.tugs) {
      t.ph = (t.ph + dt * t.v) % 1; const n = t.i, a = n * 2.399; let from = dep, sc = i === 13 ? 1 - ss(out / .3) : 1
      if (i === 0) { const w = n % 3; from = w ? V(-36, 98, 44) : V(54, 108, 46); aim.copy(V(6, 94, 48)).addScaledVector(t.o, 34); if (this.idx === 0 && f < .34) { aim.copy(this.ob[w ? 'asteroid' : 'iceball'].grp.position).addScaledVector(d.copy(t.o).normalize(), 13 + n % 5); t.t.copy(aim) } }
      else if (F.length) { const g = F[n % F.length], x0 = g.m.root.position.x, X0 = g.sweep ? (n % 2 ? 1 : -1) * 236 * g.p : g.fx === 'x' ? x0 + lerp(g.x0, g.x1, g.p) : x0 + lerp(g.x0, g.x1, .5 + t.o.x * .9), r = (g.sweep ? 6 : Math.min(g.r1, 60)) + 2, b = -a % 2.6 + .4; aim.set(X0 + t.o.y * 5, r * Math.cos(b), -r * Math.sin(b)) }
      else aim.set(t.o.x * 420, 62 + 14 * t.o.y, -20 + 60 * t.o.z)
      if (t.first || this.snap) { t.t.copy(aim); t.first = false } else t.t.lerp(aim, Math.min(1, dt * .8))
      const go = t.ph < .5, u = ss(go ? t.ph * 2 : 2 - t.ph * 2), dv = .01; const at = (u, o) => { c.copy(from).add(t.t).multiplyScalar(.5).add(V(t.o.x * 60, -10 + t.o.y * 30, 34 + t.o.z * 40)); if (!go) c.addScalar(9); return o.set(0, 0, 0).addScaledVector(from, (1 - u) ** 2).addScaledVector(c, 2 * u * (1 - u)).addScaledVector(t.t, u * u) }
      if (i === 0 && f < .34) { p.copy(t.t); d.set(1, -.25, .6).normalize() } else { at(u, p); at(clamp(u + (go ? dv : -dv)), d); d.sub(p); if (d.lengthSq() < 1e-8) d.copy(X); d.normalize() }
      Q.setFromUnitVectors(X, d); S.setScalar(sc * (i === 7 || i === 8 ? .7 : 1.05)); M.compose(p, Q, S); if (n === 1) this.tugP = p.clone(); for (const m of this.tug) m.setMatrixAt(n, new THREE.Matrix4().multiplyMatrices(M, m.userData.l))
    }
    const show = i === 12; for (let n = 0; n < 12; n++) { const a = (-70 + (n % 6) * 60 + 12) * Math.PI / 180, x = -122 + (n < 6 ? 13 : -13), k = ss((f - n * .02) / .16) - ss((f - .82 - n * .008) / .16), r = 47 + (1 - k) * 190, y = r * Math.cos(a), z = -r * Math.sin(a) * 1; p.set(x + (1 - k) * -60, y, z); Q.setFromAxisAngle(X, a * 2); S.setScalar(show && k > .02 ? 1.5 : 0); M.compose(p, Q, S); if (n === 2) this.tanP = p.clone(); for (const m of this.tan) m.setMatrixAt(n, new THREE.Matrix4().multiplyMatrices(M, m.userData.l)) }
    for (const m of this.tan) { m.visible = show; m.instanceMatrix.needsUpdate = true } for (const m of this.tug) { m.instanceMatrix.needsUpdate = true; m.visible = !(i === 13 && out > .3) } this.snap = false
  }
  /** 標籤位置 */
  pOf(k) { const [c, part] = k.split(':'); return this.P?.find(g => g.code === c && g.objs.some(q => q.part === part))?.p ?? 0 }
  tag(k, o, until) {
    const [c, part] = k.split(':'); if (part) { const m = this.models[c], g = m?.ready && this.P?.find(g => g.code === c && g.objs.some(q => q.part === part && q.grp.visible)); return !!g && g.p > (g.fx === 'a' || g.fx === 'out' ? .75 : .3) && !(until && this.pOf(until) > .35) && !!m.anchor(part, o) }
    const ax = k === CFG.axis; if (POS[k]) { o.set(this.models[k]?.x0 ?? 0, ax ? 4 : k === 'M10' ? 40 : POS[k].r * .8, ax ? 3 : k === 'M10' ? 40 : POS[k].r * .3); return ax || this.P?.some(g => g.code === k && !g.skin && g.p > .04) }
    if (/^gantry/.test(k)) { const g = this.G?.['ABC'.indexOf(k[6])]; if (!g?.visible) return false; o.set(g.position.x, 53, 0); return true }
    if (k === 'tug' || k === 'tanker') { const p = k === 'tug' ? this.tugP : this.tanP; if (!p) return false; o.copy(p); return true }
    if (k === 'wheel') { const w = this.W?.[1]; if (!w?.visible) return false; o.copy(w.position); return true }
    if (k === 'yard') { o.set(105, 58, 0); return this.T > 1.5 }
    const q = this.ob?.[k]; if (!q?.grp.visible) return false; o.copy(q.grp.position); o.y += k === 'smelter' ? 14 : 8; return true
  }
  // ---------------------------------------------------------- 進出與時間
  enter(code) { for (const m of Object.values(this.models)) { m.ck = 0; for (const o of m.objs) m.seat(o) } this.on = true; this.code = code ?? null; this._pn = null; this.cutK = code ? { [code]: 1 } : {}; this.yard.visible = !code; this.jump = this.snap = true }
  leave() {
    this.on = false; this.play = false; this.yard.visible = false; if (this.sk) this.sk.m.visible = false
    for (const c of new Set([...IDS, this.code])) { const m = this.models[c]; if (!m) continue; for (const o of m.objs) { for (const q of o.meshes) { if (q.userData.mat) q.material = q.userData.mat; q.customDepthMaterial = undefined; q.visible = true } o.grp.position.set(0, 0, 0); o.grp.updateMatrix(); o._mv = false } m.explode = -1; m.cut = null; m.angle = NaN }
  }
  seek(T) { this.T = clamp(T, 0, this.stages.length - 1e-4); this.jump = this.snap = true }
  tick(dt) { if (!this.play || this.wait) return false; const a = this.idx; this.T += dt * this.speed / this.secs; if (this.T >= this.stages.length) { this.T = this.stages.length - 1e-4; this.play = false } return this.idx !== a || !this.play }
  year() { const [a, b] = this.stageNow.y; return Math.round(lerp(a, b, clamp((this.T - this.idx) / .9))) }
  progress(c) { let s = 0, n = 0; for (const g of this.P ?? []) if (c === CFG.axis ? g.skin : g.code === c && !g.skin) { s += g.p ?? 0; n++ } return n ? s / n : 0 }
  lights() { const c = this.code ?? (this.stageNow.sun ? this.stageNow.cut[0] : null); const cold = this.code && /M1[12]/.test(c) && this.idx < 5; return c ? [cold ? this.man[c].lights.map(l => ({ ...l, color: '#dfe8ff', power: l.power * .3 })) : this.man[c].lights, this.models[c].x0, TUNE[c]?.light ?? 1] : null }
}
