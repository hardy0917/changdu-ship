import * as THREE from 'three'
import { Build, POS, SHIP, clamp, ss, lerp, V, rnd } from './build.js'
import { STAGES } from './ship.js'

const SEED = V(-140, -60, 4), HUB = V(-60, 128, 44), PSR = V(-202, 0, 0), UP = new THREE.Vector3(0, 1, 0), X = new THREE.Vector3(1, 0, 0)
// 船身截面 (同 blender/kit_n.py)，給蜘蛛的腳、藍圖線和飛行路線用
const KX = [-250, -224, -186, -180, -140, -126, -112, -68, -32, -20, 40, 62, 104, 164, 204, 226, 250]
const HULL = { W: [20, 22, 26, 27, 31, 33, 52, 56, 56, 54, 43, 37, 35, 32, 26, 22, 20], hw: [18, 20, 23, 24, 28, 29, 30, 30.5, 31, 31, 31, 30.5, 30, 27, 22, 19, 17], zt: [11, 12, 14, 14, 15.5, 16, 16, 16, 16, 16, 16, 16, 16, 15, 13, 11.5, 10], zw: [-3, -3, -4, -4, -5, -5.5, -6, -6, -6, -6, -6, -6, -6, -5, -4, -3.5, -3], kw: [8, 9, 10, 10, 12, 13, 14, 15, 15, 15, 15, 15, 14, 12, 9, 7, 6], zb: [-17, -18, -21, -21, -25, -26, -27, -28, -28, -28, -28, -28, -27, -24, -19, -16, -13] }
const at = (T, x) => { let i = 0; while (i < KX.length - 2 && x > KX[i + 1]) i++; return lerp(T[i], T[i + 1], clamp((x - KX[i]) / (KX[i + 1] - KX[i]))) }
const ring = x => { const W = at(HULL.W, x), h = at(HULL.hw, x), t = at(HULL.zt, x), b = at(HULL.zb, x), k = at(HULL.kw, x), w = at(HULL.zw, x); return [[W, t], [h, t - 6], [h, w - 2], [k, b], [-k, b], [-h, w - 2], [-h, t - 6], [-W, t]] }      // (y, z)
/** 從船軸往角度 a 看出去，船殼有多遠 */
const reach = (x, a) => { const c = Math.sin(a), s = Math.cos(a), P = ring(x); let r = 60; for (let i = 0; i < 8; i++) { const [y0, z0] = P[i], [y1, z1] = P[(i + 1) % 8], dy = y1 - y0, dz = z1 - z0, d = c * dz - s * dy; if (Math.abs(d) < 1e-6) continue; const t = (y0 * dz - z0 * dy) / d, u = (y0 * s - z0 * c) / d; if (t > 0 && u >= -.01 && u <= 1.01) r = Math.min(r, t) } return r }

/** 圖南號的工地：蟹狀星雲、中子星、會自己變多的母機、掃塵帆、流索蜘蛛 */
const fr30 = o => (o._fr = (o._fr ?? 0) + 1) % 20 === 0
export class BuildN extends Build {
  get pp() { return { x: -249, r0: '10.', r1: '22.', len: '560.' } }
  /** 骨架織好到上裝甲之間都看得到裡面，所以前面各段的內部都要先載好 */
  needs(i = this.idx) { const own = super.needs(i); if (this.code || i < 6 || i > 12) return own; return [...new Set([...own, ...SHIP])] }
  bare(c) { return this.T >= 3 && this.T < 13 && !!this.models[c]?.ready }
  rig() {
    if (this.ob) return; const by = this.ob = {}; for (const o of this.X.objs) { by[o.name.replace(/[._]?\d+$/, '')] = o; o.grp.visible = false; o.grp.matrixAutoUpdate = true }
    for (const n of ['pulsar', 'lighthouse', 'hub']) for (const q of by[n].meshes) q.castShadow = q.receiveShadow = false
    by.pulsar.grp.position.copy(PSR); by.lighthouse.grp.position.copy(PSR); by.hub.grp.position.copy(HUB)
    const pal = n => { const L = this.swarm(n[0], n[1]); for (const m of L) m.castShadow = false; (this.all ??= []).push(L); return L }; this.wk = 4
    // 母機：第 0 台在中央，後面照距離一圈圈往外多
    this.seeds = pal(['seed', 768]); this.seedP = [new THREE.Vector3()]; while (this.seedP.length < 768) { const u = Math.cbrt((this.seedP.length + 5) / 773), a = rnd() * 6.283, z = rnd() * 2 - 1, r = Math.sqrt(1 - z * z); this.seedP.push(new THREE.Vector3(r * Math.cos(a) * 1.5, z * .55, r * Math.sin(a)).multiplyScalar(16 + 150 * u)) }
    this.sails = pal(['sail', 90]); this.sl = Array.from({ length: 90 }, () => ({ a: rnd() * 6.283, r: 60 + 210 * Math.sqrt(rnd()), h: (rnd() - .5) * 130, v: .5 + rnd(), s: .7 + rnd() * .8 }))
    this.haul = pal(['beetle', 80]); this.bees = pal(['bee', 150]); this.tug = pal(['tug', 48]); this.fly = pal(['rescue', 40]); this.pro = pal(['proto', 4]); this.dwf = pal(['dwarf', 10])
    this.hl = Array.from({ length: 80 }, (_, i) => ({ ph: rnd(), v: .03 + rnd() * .03, o: new THREE.Vector3(rnd() - .5, rnd() - .5, rnd() - .5), t: new THREE.Vector3(), i, first: true })); this.bo = Array.from({ length: 150 }, () => [rnd(), rnd(), rnd(), .6 + rnd()])
    this.G = [0, 1].map(i => { const g = new THREE.Group(), body = this.copy('spider'); g.add(body); g.userData = { x: 0, body, L: Array.from({ length: 8 }, (_, k) => { const a = (k * 45 + 22) * Math.PI / 180, h = new THREE.Group(), b = this.copy('leg'); h.rotation.x = -a; b.position.y = 14; h.add(b); g.add(h); return { h, b, a, k: k + i * 8 } }) }; this.yard.add(g); return g })
    this.saN = 7; this.nebula(); this.ghost(); this.plume(); this.initSparks(); this.Y = [{ m: this.X, code: 'Z02', objs: [by.hub], fx: 'a', hot: 0, a: 2.05, b: 2.5, ...this.bounds([by.hub], this.X) }]
  }
  /** 蟹狀星雲：一根根發光的絲，材料用掉就變淡 */
  nebula() {
    const P = [], C = [], Z = [], pal = ['#ff6a3a', '#ff9a4a', '#4fa8ff', '#7ce0c8', '#c46aff'].map(c => new THREE.Color(c)), d = new THREE.Vector3()
    for (let f = 0; f < 120; f++) { d.set(rnd() - .5, rnd() - .5, rnd() - .5).normalize(); const c = pal[Math.floor(rnd() * rnd() * 5)], r = 230 + 260 * rnd(), p = new THREE.Vector3(d.x * r * 1.5, d.y * r * .8, d.z * r), v = new THREE.Vector3(rnd() - .5, rnd() - .5, rnd() - .5).multiplyScalar(26); for (let k = 0; k < 34; k++) { v.x += (rnd() - .5) * 12; v.y += (rnd() - .5) * 12; v.z += (rnd() - .5) * 12; v.clampLength(6, 24); p.add(v); P.push(p.x - 60, p.y, p.z); C.push(c.r, c.g, c.b); Z.push(30 + 90 * rnd()) } }
    for (let k = 0; k < 260; k++) { P.push((rnd() - .5) * 900 - 60, (rnd() - .5) * 460, (rnd() - .5) * 700); const c = pal[2]; C.push(c.r * .5, c.g * .6, c.b * .7); Z.push(160 + 160 * rnd()) }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('z', new THREE.Float32BufferAttribute(Z, 1))
    this.neb = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { k: { value: 0 }, h: { value: 900 }, dc: { value: 400 } }, vertexShader: 'attribute vec3 color; attribute float z; varying vec3 c; uniform float h,dc; void main(){ vec4 m=modelViewMatrix*vec4(position,1.); float d=-m.z; c=color*smoothstep(dc*.95,dc*1.35,d); gl_PointSize=min(z*h/max(d,1.),420.); gl_Position=projectionMatrix*m; }', fragmentShader: 'varying vec3 c; uniform float k; void main(){ float r=length(gl_PointCoord-.5)*2.; float a=max(0.,1.-r); gl_FragColor=vec4(c*a*a*k,1.); }' }))
    this.neb.frustumCulled = false; this.neb.renderOrder = -5; this.yard.add(this.neb)
  }
  /** 還沒蓋的部分先畫成藍圖線 */
  ghost() {
    this.gh = {}; for (const c of SHIP) {
      const m = this.models[c], q = POS[c]; if (!m?.ready) continue; const P = [], h = q.len / 2 - .4, R = k => { const x = -h + 2 * h * k / 4; return ring(q.x + x).map(([y, z]) => [x, z, -y]) }
      for (let k = 0; k < 5; k++) { const A = R(k), B = k < 4 && R(k + 1); A.forEach((p, i) => { P.push(...p, ...A[(i + 1) % 8]); if (B) P.push(...p, ...B[i]) }) }
      const l = this.gh[c] = new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(P, 3)), new THREE.LineBasicMaterial({ color: '#6fa8e8', transparent: true, opacity: 0, depthWrite: false })); l.position.x = m.x0; l.frustumCulled = false; this.yard.add(l)
    }
  }
  put(L, n, p, q, s) { const M = this._M ??= new THREE.Matrix4(), S = this._S ??= new THREE.Vector3(), T = this._T ??= new THREE.Matrix4(); M.compose(p, q, S.setScalar(s)); for (const m of L) m.setMatrixAt(n, T.multiplyMatrices(M, m.userData.l)) }
  show(L, v) { for (const m of L) { m.visible = v; if (v) m.instanceMatrix.needsUpdate = true } }
  scene(dt) {
    const T = this.T, i = this.idx, f = T - i, O = this.ob, now = this.now += dt, out = i === 13 ? f : 0; if (!O) return
    const p = new THREE.Vector3(), q = new THREE.Quaternion(), d = new THREE.Vector3(), e = new THREE.Euler(), cam = this.stage.cam.position
    for (const g of this.Y) { const k = Math.min(clamp((T - g.a) / (g.b - g.a)), 1 - ss((T - 12) / .7)); for (const o of g.objs) { if (o.grp.visible !== k > 0) this.ch = true; o.grp.visible = k > 0; if (k > 0) this.dress(o, g, k); if (k > 0 && k < 1) this.ch = true } } O.hub.grp.rotation.x = now * .06
    // 中子星：一開始光束亂掃，圍起來以後慢慢扶正，再交給正式的引擎模型
    const lit = T < 3.55, tilt = .62 * (1 - ss((T - 3.3) / .6)); O.pulsar.grp.visible = lit; O.pulsar.grp.rotation.x = now * 1.5; O.lighthouse.grp.visible = T < 4.7; O.lighthouse.grp.scale.setScalar(1 - .97 * ss((T - 4.2) / .45)); O.lighthouse.grp.rotation.set(now * .9, 0, tilt, 'XYZ')
    this.neb.material.uniforms.k.value = lerp(.085, .02, ss((T - 1.6) / 8)) * (1 - .5 * out); this.neb.material.uniforms.h.value = this.stage.h * this.stage.r.getPixelRatio() / 2 / Math.tan(this.stage.cam.fov * Math.PI / 360) * .55; this.neb.rotation.y = now * .002; this.neb.material.uniforms.dc.value = cam.distanceTo(this.stage.ctl.target)
    this.swarmSeeds(T, now, p, q, e)
    // 掃塵帆
    const sv = T > 1.96 && T < 12.8, ks = ss((T - 2) / .5) * (1 - ss((T - 9) / 3.6)), far = 1 + 1.1 * ss((T - 3) / 1.4); if (sv) this.sl.forEach((s, n) => { const a = s.a + now * .012 * s.v, r = s.r * far; p.set(-90 + r * 1.25 * Math.cos(a), s.h * far + Math.sin(now * .3 + n) * 3, r * Math.sin(a)); d.set(-Math.sin(a) * 1.25, 0, Math.cos(a)).normalize(); q.setFromUnitVectors(X, d); if (n === this.saN) this.saP = p.clone(); this.put(this.sails, n, p, q, s.s * Math.min(1, ss((T - 2 - n * .004) / .4)) * ks * 1.3 * ss((p.distanceTo(cam) - 110) / 70)) }); this.show(this.sails, sv); if (sv && fr30(this)) { const see = n => { this.sails[0].getMatrixAt(n, this._M ??= new THREE.Matrix4()); if (this._M.determinant() < .05) return 0; d.setFromMatrixPosition(this._M).project(this.stage.cam); return d.z < 1 && d.x > -.75 && d.x < .1 && d.y > -.25 && d.y < .45 }; if (!see(this.saN)) this.saN = this.sl.findIndex((_, n) => see(n)) }
    this.spiders(dt, T, now); this.haulers(dt, i, f, now, out); this.arrive(T, now, p, q, d); this.launch(T, f, i, now, p, q, d)
    for (const c in this.gh) { const g = this.gh[c], P = this.P.filter(q => q.code === c && !q.skin), n = P.reduce((s, q) => s + (q.p > 0 ? 1 : 0), 0) / P.length, k = (T > 2.6 && T < 6.95 ? 1 : 0) * (1 - Math.min(1, n * 4)) * .2; g.material.opacity += (k - g.material.opacity) * Math.min(1, dt * 3); g.visible = g.material.opacity > .004 }
    const fire = out ? 2.4 * ss((out - .14) / .3) : 0; this.pl.material.uniforms.k.value = fire; this.pl.visible = fire > .01; this.jump = this.snap = false; if (this.wk > 0) { this.wk--; for (const L of this.all) for (const m of L) m.visible = true }      // 先送進顯示卡，之後出現才不會頓
  }
  /** 1 → 2 → 4 → …：每一台新的都從一台舊的旁邊分出來 */
  swarmSeeds(T, now, p, q, e) {
    const v = T < 3.2; if (v) { const g = T < 1 ? .55 * ss((T - .3) / .7) : 1 + (T - 1) * 9.6, done = T < 1 ? 1 : 2 ** Math.floor(g), fr = T < 1 ? g : g - Math.floor(g), wide = ss((T - 1) / .9), away = ss((T - 2.3) / .8)
      for (let n = 0; n < 768; n++) { const born = n < done, kid = n >= done && n < done * 2, s = born ? 1 : kid ? .12 + .88 * ss(T < 1 ? fr : (fr - .1) / .8) : 0; p.copy(this.seedP[n]); if (n === 1) p.multiplyScalar(lerp(.8, 1, wide)); if (kid || born) { const m = this.seedP[n - done] ?? this.seedP[0]; if (kid) p.lerpVectors(m, this.seedP[n], T < 1 ? 1 : ss(fr)) } if (n === 1 && T < 1) p.set(9, -5, 9)
        else if (n === 1) p.lerpVectors(new THREE.Vector3(9, -5, 9), this.seedP[1], ss((T - 1) / .3)); p.multiplyScalar(1 + away * 1.4).add(SEED); p.y += Math.sin(now * .5 + n) * .6; e.set(Math.sin(now * .3 + n) * .2, n * 1.7 * (n ? 1 : 0) + .5 + now * .03, 0); q.setFromEuler(e); this.put(this.seeds, n, p, q, s * lerp(T < 1 ? 1.3 : 1.3, .62, wide) * (1 - away)); if (n < 2) (this.seP ??= [])[n] = { p: p.clone(), s } } }
    this.show(this.seeds, v)
  }
  /** 兩隻流索蜘蛛：先拉龍骨，再把骨架往外織 */
  spiders(dt, T, now) {
    const k = ss((T - 4.93) / .12) * (1 - ss((T - 7) / .25)), F = this.front, sw = F.find(q => q.sweep)?.p, out = this.stageNow.out && this.idx === 6; let mp = sw ?? (T > 5.86 ? 1 : 0)
    this.G.forEach((g, n) => {
      g.visible = k > .01; if (!g.visible) return; g.scale.setScalar(k); const U = g.userData; let x = (n ? 1 : -1) * 234 * mp; if (out) { const w = clamp((T - 6.05) / .82); x = lerp(-178, 246, w) - (n ? 0 : 34) }
      const dx = x - U.x; U.x = this.jump || Math.abs(dx) > 200 ? x : U.x + clamp(dx * Math.min(1, dt * 3), -120 * dt, 120 * dt); g.position.x = U.x; U.body.rotation.x = now * .08
      for (const l of U.L) { const w = Math.sin(now * 2.4 + l.k * 2.4), R = out ? reach(U.x, l.a) : 17 + 2 * w; l.b.scale.set(1, clamp((R - 14) / 21, .12, 2.4), out ? 1 : .7); l.b.position.x = w * (this.play ? 2.2 : .4); l.h.rotation.x = -l.a + .06 * Math.cos(now * 1.2 + l.k) }
    })
  }
  /** 搬運甲蟲、引力拖船、焊接蜂 */
  haulers(dt, i, f, now, out) {
    const T = this.T, p = new THREE.Vector3(), d = new THREE.Vector3(), c = new THREE.Vector3(), q = new THREE.Quaternion(), F = this.front.filter(g => g.code !== 'Z02'), aim = new THREE.Vector3(), v = T > 2 && T < 13.3, k = ss((T - 2.2) / .4) * (1 - ss((T - 13) / .28))
    const goal = (n, o) => { if (!F.length) return i < 5 ? o.copy(PSR).add(V((o.x * 0 + ((n * 7) % 11) - 5) * 3, -26, ((n * 5) % 9) - 4)) : o.set(((n * 37) % 100 - 50) * 4.4, 40 + n % 13, 30 + n % 17); const g = F[n % F.length], x0 = g.m.root.position.x, x = g.sweep ? (n % 2 ? 1 : -1) * 234 * g.p : x0 + (g.fx === 'x' ? lerp(g.x0, g.x1, g.p) : lerp(g.x0, g.x1, ((n * .618) % 1) * .9 + .05)), a = n * 2.4 % 2.7 - .5, r = g.sweep ? 7 : Math.min(g.r1, reach(x, a)) + 2; return o.set(x, r * Math.cos(a), r * Math.sin(a)) }
    if (v) for (const t of this.hl) {
      t.ph = (t.ph + dt * t.v) % 1; const n = t.i; if (i === 2) { const s = this.sl[n]; aim.set(-90 + s.r * 1.25 * Math.cos(s.a), s.h, s.r * Math.sin(s.a)) } else goal(n, aim); if (t.first || this.snap) { t.t.copy(aim); t.first = false } else t.t.lerp(aim, Math.min(1, dt * .8))
      const go = t.ph < .5, u = ss(go ? t.ph * 2 : 2 - t.ph * 2), at = (u, o) => { c.copy(HUB).add(t.t).multiplyScalar(.5).add(V(t.o.x * 70, -20 + t.o.y * 30, 34 + t.o.z * 34)); if (!go) c.addScalar(9); return o.set(0, 0, 0).addScaledVector(HUB, (1 - u) ** 2).addScaledVector(c, 2 * u * (1 - u)).addScaledVector(t.t, u * u) }
      at(u, p); at(clamp(u + (go ? .01 : -.01)), d); d.sub(p); if (d.lengthSq() < 1e-8) d.copy(X); d.normalize(); q.setFromUnitVectors(X, d); if (n === 4) this.haP = p.clone(); this.put(this.haul, n, p, q, k * (i === 2 ? 1.3 : .75))
    } this.show(this.haul, v)
    const G = F.filter(g => g.hot), bv = T > 3 && T < 13; if (bv) for (let n = 0; n < 150; n++) { const [a, b, z, w] = this.bo[n]; goal(n + 3, aim); const g = F[(n + 3) % (F.length || 1)], t = now * w; p.copy(aim).add(d.set((a - .5) * 14 + Math.sin(t * 1.7 + n) * 1.6, (b - .5) * 12 + Math.sin(t * 2.3 + n * 2) * 1.4 + 2, (z - .5) * 14 + Math.cos(t * 1.9 + n) * 1.6)); q.setFromAxisAngle(UP, t * .7 + n); this.put(this.bees, n, p, q, g && G.includes(g) && this.play ? .8 : 0) } this.show(this.bees, bv)
  }
  /** 拖船把原恆星和棕矮星拖進來 */
  arrive(T, now, p, q, d) {
    const tv = T > 6.98 && T < 9.2; let n = 0; const tow = (at, s, dir) => { for (let k = 0; k < 4 && n < 48; k++, n++) { const a = k * Math.PI / 2 + now * .1; p.copy(at).addScaledVector(dir, s * 1.7).add(d.set(0, Math.cos(a), Math.sin(a)).multiplyScalar(s * 1.25)); q.setFromUnitVectors(X, dir); this.put(this.tug, n, p, q, s > .1 ? 1.1 : 0) } }
    if (tv) {
      const A = this.pOfStep('N05', 2), X0 = [-27, -9, 9, 27].map(x => x + 4), z = new THREE.Vector3(), dir = new THREE.Vector3()
      for (let k = 0; k < 4; k++) { const u = ss((T - 7.92 - k * .02) / .22), s = T > 7.9 ? ss((T - 7.9) / .05) * (1 - ss((A - .35) / .4)) : 0; z.set(X0[k] + 70 * (1 - u) * (k - 1.5), 150 * (1 - u) ** 1.4, -170 * (1 - u)); dir.set(-(k - 1.5) * .3, -.62, .7).normalize(); this.put(this.pro, k, z, q.identity(), s); if (k === 1) this.prP = s > .1 && z.clone(); if (s > 0) tow(z, u > .97 ? 0 : 5 * s, dir) }
      const B = this.pOfStep('N09', 2); for (let k = 0; k < 10; k++) { const u = ss((T - 7.12 - k * .012) / .24), s = ss((T - 7.08) / .06) * (1 - ss((B - .3) / .4)), x = -160 + (k % 5 - 2) * 7; z.set(x - 90 * (1 - u) + (k % 3 - 1) * 26 * (1 - u), (k % 2 ? 7 : -7) + 130 * (1 - u) ** 1.3, (k < 5 ? 8 : -8) - 150 * (1 - u)); dir.set(.5, -.6, .62).normalize(); this.put(this.dwf, k, z, q.identity(), s); if (k === 2) this.dwP = s > .1 && u < .99 && z.clone(); if (s > 0 && k < 6) tow(z, u > .97 ? 0 : 4 * s, dir) }
      while (n < 48) this.put(this.tug, n++, p, q, 0)
    } else this.prP = this.dwP = null
    this.show(this.tug, tv); this.show(this.pro, tv); this.show(this.dwf, tv)
  }
  pOfStep(c, s) { return this.P?.find(g => g.code === c && g.step === s && !g.skin)?.p ?? 0 }
  /** 第一次出勤：救援艦沿甲板加速，衝出船頭 */
  launch(T, f, i, now, p, q, d) {
    const v = i === 13 && f > .3; this.reP = null; if (v) for (let n = 0; n < 40; n++) { const lane = n % 3, w = clamp((f - .32 - n * .0155) / .13, 0, 1.6), x = -120 + 300 * Math.min(w, 1) ** 2 + (w > 1 ? (w - 1) * 900 : 0), up = w > 1 ? (w - 1) ** 1.4 * 190 : 0, y = -13 - lane * 9, fan = w > 1 ? (lane - 1) * (w - 1) * 150 : 0; p.copy(V(x, y - fan, 18.6 + up)); d.set(1, up ? .35 : 0, up ? (lane - 1) * .25 : 0).normalize(); q.setFromUnitVectors(X, d); const s = w > .02 && w < 1.55 ? 2.1 * Math.min(1, w * 8) * (1 - ss((w - 1.3) / .25)) : 0; this.put(this.fly, n, p, q, s); if (s > .5 && w > .85 && w < 1.2) this.reP = p.clone() } this.show(this.fly, v)
  }
  tag(k, o, until) {
    if (/^spider/.test(k)) { const g = this.G?.[k[6] === 'A' ? 0 : 1]; if (!g?.visible) return false; o.set(g.position.x, 26, 0); return true }
    if (k === 'seed0' || k === 'child0') { const s = this.seP?.[k === 'seed0' ? 0 : 1]; if (!s || s.s < .15 || this.T > 2.3) return false; o.copy(s.p); o.y += 3; return true }
    if (k === 'pulsar') { if (!this.ob?.pulsar.grp.visible) return false; o.copy(PSR); o.y += 3; return true }
    if (k === 'hub') { if (!this.ob?.hub.grp.visible) return false; o.copy(HUB); o.y += 22; return true }
    const P = { sail: this.T > 2.2 && this.T < 3 && this.saN >= 0 && this.saP, beetle: this.T > 2.3 && this.haP, proto: this.prP, dwarf: this.dwP, rescue: this.reP }; if (k in P) { if (!P[k]) return false; o.copy(P[k]); return true }
    return super.tag(k, o, until)
  }
}
