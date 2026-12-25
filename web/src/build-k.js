import * as THREE from 'three'
import { Build, POS, SHIP, clamp, ss, lerp, V, rnd } from './build.js'
import { STAGES } from './ship.js'

const HOLE = V(-128, 0, 0), CAL = V(40, 160, 105), FORGE = V(-20, 112, 62), JUP = V(-120, 1180, -430)
/** 北冥號的工地：木星與木衛四當背景，織船環沿著船身走 */
export class BuildK extends Build {
  get pp() { return { x: -249, r0: '11.', r1: '20.', len: '460.' } }
  /** 骨架織好到封殼之間都看得到裡面，所以前面各段的內部都要先載好 */
  needs(i = this.idx) { const own = super.needs(i); if (this.code || i < 6 || i > 12) return own; return [...new Set([...own, ...SHIP])] }
  bare(c) { return this.T >= 1 && this.T < 13 && !!this.models[c]?.ready }
  rig() {
    if (this.ob) return; const by = this.ob = {}; for (const o of this.X.objs) { by[o.name.replace(/[._]?\d+$/, '')] = o; o.grp.visible = false; o.grp.matrixAutoUpdate = true }
    this.G = [0, 1, 2].map(i => { const g = new THREE.Group(); g.add(this.copy('loom')); g.userData = { x: [-160, 0, 160][i], b: [34, 60, 86, 112, 138, 164, 190, 216].map((a, k) => { const h = new THREE.Group(), b = this.copy('needle'); h.add(b); g.add(h); return { h, b, a, r: 46, k: k + i * 8 } }) }; this.yard.add(g); return g })
    this.W = [[-90, 84, 30], [70, 90, 40], [190, 70, 34]].map(p => { const w = this.copy('wheel'); w.position.copy(V(...p)); this.yard.add(w); return w })
    this.tug = this.swarm('tug', 90); this.tan = this.swarm('tanker', 16); this.tra = this.swarm('tractor', 10); this.tugs = Array.from({ length: 90 }, (_, i) => ({ ph: rnd(), v: .03 + rnd() * .03, o: new THREE.Vector3(rnd() - .5, rnd() - .5, rnd() - .5), t: new THREE.Vector3(), i, first: true }))
    const hb = this.hb = new THREE.Group(); hb.add(new THREE.Mesh(new THREE.SphereGeometry(2.3, 40, 24), new THREE.MeshBasicMaterial({ color: '#000' }))); for (const [r, t, c, k] of [[2.75, .16, '#ffe9c8', 3], [3.5, .05, '#ff9a55', 2.4]]) { const m = new THREE.Mesh(new THREE.TorusGeometry(r, t, 10, 80), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k) })); m.rotation.y = 1.2; hb.add(m) } this.yard.add(hb)
    by.jupiter.grp.visible = by.callisto.grp.visible = true; by.jupiter.grp.position.copy(JUP); by.forge.grp.position.copy(FORGE); for (const q of by.jupiter.meshes) q.castShadow = q.receiveShadow = false
    this.ghost(); this.plume(); this.initSparks(); this.Y = ['forge', 'callisto_rig'].map((n, i) => ({ m: this.X, code: 'Y02', objs: [by[n]], fx: i ? 'a' : 'x', hot: 0, a: 2.02 + i * .12, b: 2.5 + i * .2, ...this.bounds([by[n]], this.X) }))
  }
  scene(dt) {
    const T = this.T, st = this.stageNow, i = this.idx, f = T - i, O = this.ob, now = this.now += dt, out = i === 13 ? f : 0; if (!O) return; const last = this._xs ?? 0, run = this.play ? 1 : 0
    for (const g of this.Y) { const p = clamp((T - g.a) / (g.b - g.a)); for (const o of g.objs) { if (o.grp.visible !== p > 0) this.ch = true; o.grp.visible = p > 0; if (p > 0) this.dress(o, g, p); if (p > 0 && p < 1) this.ch = true } }
    // 啟航：木星、衛星和工地慢慢落到船尾後方
    const back = ss((out - .62) / .38), away = V(-900 * back, 0, 0); O.jupiter.grp.position.copy(JUP).addScaledVector(away, .55); O.jupiter.grp.rotation.y = now * .004
    const sc = Math.cbrt(lerp(1, .5, clamp((T - 2.2) / 9.8))); for (const n of ['callisto', 'callisto_rig']) { const g = O[n].grp; g.position.copy(CAL).add(away); g.scale.setScalar(n === 'callisto' ? sc : lerp(1, sc, .8)); g.rotation.y = now * (n === 'callisto' ? .02 : -.03) } O.forge.grp.position.copy(FORGE).add(away); O.forge.grp.rotation.x = now * .05
    // 黑洞由重力牽引船拖進來
    const k0 = i === 0 ? ss(f / .52) : 1, hp = V(-128 - 210 * (1 - k0), 250 * (1 - k0) ** 1.4, 130 * (1 - k0)); this.hb.visible = T < .62; this.hb.position.copy(hp); this.holeP = this.hb.visible ? hp : HOLE
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), p = new THREE.Vector3(), d = new THREE.Vector3(.8, -.32, .5).normalize(), X = new THREE.Vector3(1, 0, 0), lv = ss((T - 1.05) / .5)
    for (let n = 0; n < 10; n++) { const a = n * Math.PI / 5 + now * .16, r = 13 + (n % 2) * 4 + lv * 150; p.copy(hp).add(new THREE.Vector3((n % 2 ? 9 : -5) + lv * 60, r * Math.cos(a), r * Math.sin(a))); Q.setFromUnitVectors(X, k0 < .99 ? d : new THREE.Vector3(0, -Math.cos(a), -Math.sin(a))); S.setScalar(lv < .98 ? 1 : 0); M.compose(p, Q, S); if (n === 2) this.traP = p.clone(); for (const m of this.tra) m.setMatrixAt(n, new THREE.Matrix4().multiplyMatrices(M, m.userData.l)) } for (const m of this.tra) { m.visible = T < 1.6; m.instanceMatrix.needsUpdate = true }
    this.W.forEach((w, k) => { w.visible = T > 2.3 + k * .2 && back < .05; w.children.forEach(c => { c.userData.m ??= c.matrix.clone(); c.matrix.makeRotationX(now * .14).multiply(c.userData.m) }) })
    this.looms(dt, T, st, now, out); this.fleet(dt, i, f, out)
    for (const c in this.gh) { const g = this.gh[c], P = this.P.filter(q => q.code === c && !q.skin), n = P.reduce((s, q) => s + (q.p > 0 ? 1 : 0), 0) / P.length, k = (T > 2.2 && T < 6 ? 1 : 0) * (1 - Math.min(1, n * 4)) * .22; g.material.opacity += (k - g.material.opacity) * Math.min(1, dt * 3); g.visible = g.material.opacity > .004 }
    const fire = out ? .15 * ss((out - .5) / .06) + 2.6 * ss((out - .56) / .3) : 0; this.pl.material.uniforms.k.value = fire; this.pl.visible = fire > .01
  }
  /** 織船環：'L' 從黑洞往船尾走、'R' 往船頭走，'off' 收工離開 */
  looms(dt, T, st, now, out) {
    const F = this.front.filter(g => g.code !== 'Y02'); let mp = F.find(q => q.sweep)?.p; if (mp == null && st.out) mp = clamp((T - this.idx - .04) / .84); if (mp == null) mp = T > 3.8 ? 1 : 0
    this.G.forEach((g, k) => {
      g.visible = T > 3 + k * .03 && out < .6; const U = g.userData; let x = st.G?.[k] ?? U.x, act = null; const lift = x === 'off' ? ss(out / .5) : 0; if (x === 'off') x = U.x; g.position.y = 240 * lift
      if (x === 'L') x = lerp(st.out ? -120 : 0, -236, mp); if (x === 'R') x = lerp(st.out ? -120 : 0, 238, mp); const sw = typeof st.G?.[k] === 'string' && st.G[k] !== 'off'
      if (sw) act = F.length ? { r1: st.out ? POS.K05.r * Math.sqrt(Math.max(.1, 1 - Math.abs(x / 252) ** 3)) : 6 } : null
      else for (const q of F) if (!q.skin && Math.abs(POS[q.code].x - x) < 30) { act = q; x = POS[q.code].x + Math.sin(now * .2 + k) * POS[q.code].len * .36; break }
      const dx = x - U.x; U.x = Math.abs(dx) > 90 && this.jump ? x : U.x + clamp(dx * Math.min(1, dt * 1.6), -90 * dt, 90 * dt); g.position.x = U.x
      const R = act ? Math.min(39, act.r1 + .5) : 39; for (const b of U.b) { const w = act && this.play ? 1 : .12; b.r += (R + (act ? 1.6 * (1 + Math.sin(now * (1.1 + b.k * .13) + b.k)) : 1) - b.r) * Math.min(1, dt * 1.8); b.h.rotation.x = -(b.a + Math.sin(now * (.35 + b.k * .03) + b.k * 2) * 11 * w) * Math.PI / 180; b.b.position.y = b.r }
    }); this.jump = false
  }
  fleet(dt, i, f, out) {
    const now = this.now
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), p = new THREE.Vector3(), d = new THREE.Vector3(), c = new THREE.Vector3(), X = new THREE.Vector3(1, 0, 0), F = this.front.filter(g => g.code !== 'Y02'), aim = new THREE.Vector3()
    for (const t of this.tugs) {
      t.ph = (t.ph + dt * t.v) % 1; const n = t.i, a = n * 2.399, haul = n % 3 === 0 || i === 2, from = haul ? CAL : FORGE
      if (haul) aim.copy(FORGE).addScaledVector(t.o, 16); else if (F.length) { const g = F[n % F.length], x0 = g.m.root.position.x, X0 = g.sweep ? (n % 2 ? 1 : -1) * 236 * g.p : x0 + lerp(g.x0, g.x1, g.fx === 'x' ? g.p : .5 + t.o.x * .9), r = (g.sweep ? 7 : Math.min(g.r1, 38)) + 3, b = -a % 2.6 + .4; aim.set(X0 + t.o.y * 6, r * Math.cos(b), -r * Math.sin(b)) } else aim.set(t.o.x * 420, 54 + 14 * t.o.y, -20 + 60 * t.o.z)
      if (t.first || this.snap) { t.t.copy(aim); t.first = false } else t.t.lerp(aim, Math.min(1, dt * .8))
      const go = t.ph < .5, u = ss(go ? t.ph * 2 : 2 - t.ph * 2), at = (u, o) => { c.copy(from).add(t.t).multiplyScalar(.5).add(V(t.o.x * 50, -14 + t.o.y * 26, 26 + t.o.z * 30)); if (!go) c.addScalar(9); return o.set(0, 0, 0).addScaledVector(from, (1 - u) ** 2).addScaledVector(c, 2 * u * (1 - u)).addScaledVector(t.t, u * u) }
      at(u, p); at(clamp(u + (go ? .01 : -.01)), d); d.sub(p); if (d.lengthSq() < 1e-8) d.copy(X); d.normalize(); Q.setFromUnitVectors(X, d); S.setScalar(ss((this.T - 2.25) / .3) * (1 - ss(out / .4)) * 1.15); M.compose(p, Q, S); if (n === 4) this.tugP = p.clone(); for (const m of this.tug) m.setMatrixAt(n, new THREE.Matrix4().multiplyMatrices(M, m.userData.l))
    }
    for (const m of this.tug) { m.instanceMatrix.needsUpdate = true; m.visible = this.T > 2.2 && out < .42 }
    const show = i === 13 && f < .62; if (show) for (let n = 0; n < 16; n++) { const go = n % 4 !== 3, u = (now * .05 + n / 16) % 1, w = go ? u : 1 - u, A = V(20, 560, -170), B = V(166, 14, 37), C = V(120, 190, 150); if (!go) C.add(V(40, 0, 40)); p.set(0, 0, 0).addScaledVector(A, (1 - w) ** 2).addScaledVector(C, 2 * w * (1 - w)).addScaledVector(B, w * w); d.copy(C).sub(A).multiplyScalar(1 - w).addScaledVector(c.copy(B).sub(C), w).normalize(); if (!go) d.negate(); Q.setFromUnitVectors(X, d); S.setScalar(2.2 * (1 - ss((f - .4) / .2)) * Math.min(1, w * 5, (1 - w) * 9)); M.compose(p, Q, S); if (n === 1) this.tanP = p.clone(); for (const m of this.tan) m.setMatrixAt(n, new THREE.Matrix4().multiplyMatrices(M, m.userData.l)) }
    for (const m of this.tan) { m.visible = show; m.instanceMatrix.needsUpdate = true } this.snap = false
  }
  tag(k, o, until) {
    if (/^loom/.test(k)) { const g = this.G?.['ABC'.indexOf(k[4])]; if (!g?.visible) return false; o.set(g.position.x, 46 + g.position.y, 0); return true }
    if (k === 'hole0') { if (!this.hb?.visible) return false; o.copy(this.holeP); o.y += 2; return true }
    if (k === 'tractor') { if (!this.traP || this.T > .8) return false; o.copy(this.traP); return true }
    if (k === 'jupiter') { const g = this.ob?.jupiter.grp; if (!g) return false; o.copy(g.position); o.y += 250; o.x += 60; o.z += 330; return true }
    if (/^(callisto|forge)/.test(k)) { const q = this.ob?.[k]; if (!q?.grp.visible) return false; o.copy(q.grp.position); o.y += k === 'forge' ? 11 : k === 'callisto' ? 12 : 24; return true }
    if (k === 'tanker' && !this.tan?.[0]?.visible) return false
    return super.tag(k, o, until)
  }
}
