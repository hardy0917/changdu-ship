// 液體和沙土以外的三種物理：引力（吸積盤）、磁場關住電漿、光推著薄帆。都在主執行緒算，量很小。
import * as THREE from 'three'
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), TAU = Math.PI * 2, rnd = (a = 1, b = 0) => b + (a - b) * Math.random(), gauss = () => (Math.random() + Math.random() + Math.random() - 1.5) / 1.5
/** 會發光的小點：xyz＋亮度，w<0 不畫 */
function dots(n, size, ramp) {
  const g = new THREE.BufferGeometry(), a = new THREE.BufferAttribute(new Float32Array(n * 4), 4); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute('p4', a); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); const U = { S: { value: size }, H: { value: 900 }, a: { value: ramp[0] }, b: { value: ramp[1] }, c: { value: ramp[2] }, g: { value: 1 } }
  const m = new THREE.Points(g, new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'attribute vec4 p4; uniform float S,H; varying float w; void main(){ w=p4.w; vec4 m=modelViewMatrix*vec4(p4.xyz,1.); gl_Position=projectionMatrix*m; float s=S*H*projectionMatrix[1][1]/-m.z; gl_PointSize=w<0.?0.:max(1.6,s); if(w<0.) gl_Position=vec4(2.,2.,2.,1.); }', fragmentShader: 'uniform vec3 a,b,c; uniform float g; varying float w; void main(){ vec2 q=gl_PointCoord*2.-1.; float r=dot(q,q); if(r>1.) discard; float k=clamp(w,0.,1.); vec3 o=k<.5?mix(a,b,k*2.):mix(b,c,k*2.-1.); gl_FragColor=vec4(o*pow(1.-r,1.5)*g,1.); }' }))
  m.frustumCulled = false; m.renderOrder = 3; m.P = a.array; m.up = h => { a.needsUpdate = true; U.H.value = h * .5 }; m.U = U; return m
}
const col = (h, k = 1) => new THREE.Color(h).multiplyScalar(k), free = o => o.traverse(q => { q.geometry?.dispose(); q.material?.dispose() })

/** 引力：每一顆都照牛頓定律繞，靠太近就掉進去。黑洞用會「吸進去」的修正公式。 */
export class Orbit {
  constructor({ star, small }) {
    this.star = star; this.n = small ? 4000 : 9000; this.rs = star ? .13 : .12; this.GM = 1.3; this.k = 1; this.obj = new THREE.Group(); this.bound = 1.34; this.acts = [['throw', '丟一團東西'], ['heavy', '變重一倍', 'heavy'], ['reset', '重來']]
    const N = this.n; this.x = new Float32Array(N * 3); this.v = new Float32Array(N * 3); this.live = new Uint8Array(N); this.d = dots(N, .017, star ? [col('#d8452a', .8), col('#ffb070', 1), col('#dfeaff', 1.8)] : [col('#b8321c', .8), col('#ff9a45', 1.1), col('#fff3e0', 2)]); this.obj.add(this.d)
    const core = new THREE.Mesh(new THREE.SphereGeometry(star ? .1 : this.rs, 48, 24), new THREE.MeshBasicMaterial({ color: star ? col('#bcd6ff', 5) : col('#000') })); this.obj.add(core); if (!star) { const r = this.ring = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'varying vec2 u; void main(){ u=position.xy*2.; vec4 m=modelViewMatrix*vec4(0.,0.,0.,1.); m.xy+=position.xy*.62; gl_Position=projectionMatrix*m; }', fragmentShader: 'varying vec2 u; void main(){ float r=length(u)*.31, d=r-.135; float k=exp(-d*d*9000.)*2.4+smoothstep(.0,.012,d)*exp(-d*26.)*.35; gl_FragColor=vec4(vec3(1.,.74,.45)*k,1.); }' })); r.frustumCulled = false; r.renderOrder = 4; this.obj.add(r) }
    const q = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(Array.from({ length: 160 }, (_, i) => V(Math.cos(i / 160 * TAU) * 1.25, 0, Math.sin(i / 160 * TAU) * 1.25))), new THREE.LineBasicMaterial({ color: '#7f8a96', transparent: true, opacity: .35 })); this.obj.add(q); this.reset()
  }
  /** 半徑 r 的圓軌道速度 */
  vc(r) { const s = this.star ? 0 : this.rs; return Math.sqrt(this.GM * this.k * r) / (r - s) }
  seat(i, r, a = rnd(TAU)) { this.live[i] = 0; const k = i * 3, v = this.vc(r) * (1 + gauss() * .015); this.x[k] = Math.cos(a) * r; this.x[k + 1] = gauss() * .018 * r; this.x[k + 2] = Math.sin(a) * r; this.v[k] = -Math.sin(a) * v; this.v[k + 1] = gauss() * .04; this.v[k + 2] = Math.cos(a) * v }
  reset() { this.k = 1; this.heavy = false; for (let i = 0; i < this.n; i++) this.seat(i, .4 + .8 * Math.sqrt(Math.random())); this.next = 0 }
  act(b) {
    if (b === 'reset') this.reset(); else if (b === 'heavy') { this.heavy = !this.heavy; this.k = this.heavy ? 2 : 1 } else if (b === 'throw') {      // 從外圈丟一團進來，速度不夠快，會繞進去被拉長
      const a = rnd(TAU), h = rnd(.3, -.3), c = V(Math.cos(a) * 1.2, h, Math.sin(a) * 1.2), v = this.vc(1.2) * .85, m = Math.round(this.n * .13); for (let j = 0; j < m; j++) { const i = this.next = (this.next + 1) % this.n, k = i * 3, o = V(gauss(), gauss(), gauss()).multiplyScalar(.1); this.live[i] = 1; this.x[k] = c.x + o.x; this.x[k + 1] = c.y + o.y; this.x[k + 2] = c.z + o.z; this.v[k] = -Math.sin(a) * v; this.v[k + 1] = -h * .35; this.v[k + 2] = Math.cos(a) * v }
    }
  }
  step(dt, S) {
    const { x, v, n, rs, star } = this, gm = this.GM * this.k, sub = 3, h = Math.min(dt, .03) / sub, P = this.d.P; for (let s = 0; s < sub; s++) for (let i = 0, k = 0; i < n; i++, k += 3) { const X = x[k], Y = x[k + 1], Z = x[k + 2], r = Math.sqrt(X * X + Y * Y + Z * Z), q = star ? r : r - rs; if (q < (star ? .1 : .035)) { this.seat(i, .42 + .82 * Math.sqrt(Math.random())); continue } const a = -gm / (q * q * r) * h, f = 1 - h * .012; v[k] = (v[k] + X * a) * f; v[k + 1] = (v[k + 1] + Y * a) * f - Y * h * .15; v[k + 2] = (v[k + 2] + Z * a) * f; x[k] += v[k] * h; x[k + 1] += v[k + 1] * h; x[k + 2] += v[k + 2] * h; if (r > 2.6) this.seat(i, rnd(1.24, 1.1)) }
    for (let i = 0, k = 0, o = 0; i < n; i++, k += 3) { P[o++] = x[k]; P[o++] = x[k + 1]; P[o++] = x[k + 2]; P[o++] = this.live[i] ? 1 : Math.min(.8, Math.hypot(v[k], v[k + 1], v[k + 2]) * .44 - .42) } this.d.up(S.h * S.r.getPixelRatio()); return true
  }
  free() { free(this.obj) }
}

/** 磁場關住電漿：帶電粒子繞著磁力線打轉；關掉磁場就直直飛出去撞牆。ring 甜甜圈、tube 兩頭收緊的磁瓶 */
export class Plasma {
  constructor({ tube, small }) {
    this.tube = tube; this.n = small ? 1500 : 3000; this.on = true; this.B = 1; this.obj = new THREE.Group(); this.bound = tube ? 1.45 : 1.3; this.acts = [['field', '磁場', 'on'], ['hot', '加熱', 'hot'], ['reset', '重來']]; this.R = .8; this.a = .27; this.w = tube ? .4 : .4; this.L = 1.1
    const N = this.n, g = this.obj; this.x = new Float32Array(N * 3); this.v = new Float32Array(N * 3); this.t = new Float32Array(N); this.d = dots(N, .021, [col('#5a2a8c', .5), col('#b45cff', .7), col('#ffd9f4', 1.2)]); g.add(this.d); const glass = (G, side, ro) => { const m = new THREE.Mesh(G, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side, vertexShader: 'varying vec3 n,v; void main(){ vec4 m=modelViewMatrix*vec4(position,1.); v=-m.xyz; n=normalMatrix*normal; gl_Position=projectionMatrix*m; }', fragmentShader: 'varying vec3 n,v; void main(){ float e=1.-abs(dot(normalize(n),normalize(v))); gl_FragColor=vec4(vec3(.62,.72,.85),.03+.32*pow(e,3.)); }' })); m.renderOrder = ro; g.add(m) }, G = tube ? new THREE.CylinderGeometry(this.w, this.w, this.L * 2, 64, 1, true).rotateZ(Math.PI / 2) : new THREE.TorusGeometry(this.R, this.w, 32, 120).rotateX(Math.PI / 2); glass(G, THREE.BackSide, 1); glass(G, THREE.FrontSide, 5)
    this.cm = new THREE.MeshStandardMaterial({ color: '#c9703a', metalness: .85, roughness: .38, emissive: '#ff6a1f', emissiveIntensity: .25 }); const add = (q, m = this.cm) => { const o = new THREE.Mesh(q, m); o.castShadow = o.receiveShadow = true; g.add(o) }, st = new THREE.MeshStandardMaterial({ color: '#aeb6bf', metalness: .9, roughness: .4 })
    if (tube) for (const [x, k] of [[-1.02, .075], [-.9, .075], [-.45, .035], [0, .035], [.45, .035], [.9, .075], [1.02, .075]]) add(new THREE.TorusGeometry(this.w + .06, k, 14, 72).rotateY(Math.PI / 2).translate(x, 0, 0)); else { for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; add(new THREE.TorusGeometry(this.w + .07, .036, 12, 48).translate(this.R, 0, 0).rotateY(a)) } add(new THREE.TorusGeometry(this.R + .52, .022, 10, 120).rotateX(Math.PI / 2), st) } this.reset()
  }
  reset() { for (let i = 0; i < this.n; i++) this.born(i); this.on = true; this.hot = false }
  born(i) {
    const k = i * 3, s = this.hot ? 1.9 : 1.15, r = Math.abs(gauss()) * this.a * .8, b = rnd(TAU); this.t[i] = 1; if (this.tube) { this.x[k] = gauss() * .55; this.x[k + 1] = Math.cos(b) * r; this.x[k + 2] = Math.sin(b) * r } else { const a = rnd(TAU), R = this.R + Math.cos(b) * r; this.x[k] = Math.cos(a) * R; this.x[k + 1] = Math.sin(b) * r; this.x[k + 2] = Math.sin(a) * R }
    const u = V(gauss(), gauss(), gauss()).normalize().multiplyScalar(s * rnd(1.25, .75)); if (this.tube) u.x *= .55; this.v[k] = u.x; this.v[k + 1] = u.y; this.v[k + 2] = u.z
  }
  act(b) { if (b === 'reset') this.reset(); else if (b === 'field') { this.on = !this.on; if (this.on) for (let i = 0; i < this.n; i++) if (this.t[i] < 1) this.t[i] = -rnd(1.2) } else if (b === 'hot') { this.hot = !this.hot; const f = this.hot ? 1.65 : 1 / 1.65; for (let i = 0; i < this.v.length; i++) this.v[i] *= f } }
  step(dt, S) {
    const { x, v, t, n, R, a, w, L, tube } = this, sub = 4, h = Math.min(dt, .028) / sub, P = this.d.P, W = 48; this.B += ((this.on ? 1 : 0) - this.B) * Math.min(1, dt * 9); const B0 = this.B < .02 ? 0 : this.B * W
    for (let i = 0, k = 0; i < n; i++, k += 3) {
      if (t[i] < 1) { if (t[i] < 0) { t[i] += dt; if (t[i] >= 0) this.on ? this.born(i) : t[i] = 0 } else t[i] = Math.max(0, t[i] - dt * 1.1); if (t[i] === 0 && this.on) this.born(i); continue }
      let X = x[k], Y = x[k + 1], Z = x[k + 2], p = v[k], q = v[k + 1], r = v[k + 2]
      for (let s = 0; s < sub; s++) {
        let bx, by, bz; if (tube) { const u = X / L; bx = B0 * (1 + 4 * u * u) * .7; const g = -B0 * .7 * 4 * u / L; by = g * Y; bz = g * Z } else { const c = Math.hypot(X, Z), ix = X / c, iz = Z / c, e = c - R, T = B0 * R / c, po = B0 * .3 / a; bx = -iz * T - ix * Y * po; bz = ix * T - iz * Y * po; by = e * po }
        bx *= h / 2; by *= h / 2; bz *= h / 2; const m = 2 / (1 + bx * bx + by * by + bz * bz), p1 = p + q * bz - r * by, q1 = q + r * bx - p * bz, r1 = r + p * by - q * bx; p += (q1 * bz - r1 * by) * m; q += (r1 * bx - p1 * bz) * m; r += (p1 * by - q1 * bx) * m; X += p * h; Y += q * h; Z += r * h
      }
      x[k] = X; x[k + 1] = Y; x[k + 2] = Z; v[k] = p; v[k + 1] = q; v[k + 2] = r; const d = tube ? Math.hypot(Y, Z) : Math.hypot(Math.hypot(X, Z) - R, Y); if (d > w * .985 || (tube && Math.abs(X) > L)) t[i] = .99
    }
    for (let i = 0, k = 0, o = 0; i < n; i++, k += 3) { P[o++] = x[k]; P[o++] = x[k + 1]; P[o++] = x[k + 2]; P[o++] = t[i] <= 0 ? -1 : t[i] < 1 ? t[i] * .28 : Math.min(1, .32 + .3 * Math.hypot(v[k], v[k + 1], v[k + 2])) } this.d.up(S.h * S.r.getPixelRatio()); this.cm.emissiveIntensity = .05 + this.B * .3; return true
  }
  free() { free(this.obj) }
}

/** 薄帆：一張格子布，四角綁在框上。太空沒有空氣，所以抖起來要很久才停；光只會推，不會拉。 */
export class Sail {
  constructor({ black, small }) {
    const M = this.M = small ? 25 : 35, n = M * M, s = this.s = 1.9; this.light = true; this.bound = 1.42; this.acts = [['light', '開燈照它', 'light'], ['shake', '搖一搖'], ['reset', '重來']]; this.obj = new THREE.Group(); this.world = new THREE.Group(); this.x = new Float32Array(n * 3); this.o = new Float32Array(n * 3); this.L = s / (M - 1) * 1.045
    const g = this.g = new THREE.PlaneGeometry(s, s, M - 1, M - 1); g.attributes.position.setUsage(THREE.DynamicDrawUsage); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial(black ? { color: '#d2a24a', metalness: 1, roughness: .3, side: THREE.DoubleSide } : { color: '#e6ebf2', metalness: 1, roughness: .2, side: THREE.DoubleSide })); m.frustumCulled = false; m.castShadow = m.receiveShadow = true; this.world.add(m)
    const st = new THREE.MeshStandardMaterial({ color: '#59616b', metalness: .85, roughness: .4 }), h = s / 2, rod = (a, b, r = .012) => { const d = b.clone().sub(a), q = new THREE.Mesh(new THREE.CylinderGeometry(r, r, d.length(), 10), st); q.position.copy(a).addScaledVector(d, .5); q.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); q.castShadow = true; this.obj.add(q) }, hub = V(0, 0, .52); for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) rod(V(a * h, b * h, 0), hub); const c = new THREE.Mesh(new THREE.CylinderGeometry(.1, .13, .22, 8).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#d9480f', metalness: .2, roughness: .5 })); c.position.copy(hub); c.castShadow = true; this.obj.add(c)
    this.beam = new THREE.Mesh(new THREE.CylinderGeometry(1.05, 1.05, 5, 48, 1, true).rotateX(Math.PI / 2).translate(0, 0, 2.2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { k: { value: 1 } }, vertexShader: 'varying vec3 n,v,p; void main(){ p=position; vec4 m=modelViewMatrix*vec4(position,1.); v=-m.xyz; n=normalMatrix*normal; gl_Position=projectionMatrix*m; }', fragmentShader: 'uniform float k; varying vec3 n,v,p; void main(){ float e=abs(dot(normalize(n),normalize(v))); gl_FragColor=vec4(vec3(1.,.86,.7)*.035*k*pow(e,1.3)*smoothstep(-.3,.6,p.z),1.); }' })); this.dir = V(.52, -.16, -.84).normalize(); this.beam.quaternion.setFromUnitVectors(V(0, 0, 1), this.dir.clone().negate()); this.world.add(this.beam); this.new = true; this.k = 1
  }
  act(b) { if (b === 'light') this.light = !this.light; else if (b === 'reset') { this.new = true; this.light = true } else return b }
  step(dt, S, q, pos) {
    const { M, x, o, L, s } = this, h = Math.min(dt, .03), P = this.g.attributes.position.array, pin = [[0, 0], [M - 1, 0], [0, M - 1], [M - 1, M - 1]], c = V(); if (this.new) { this.new = false; for (let j = 0, k = 0; j < M; j++) for (let i = 0; i < M; i++, k += 3) { c.set((i / (M - 1) - .5) * s, (.5 - j / (M - 1)) * s, 0).applyQuaternion(q).add(pos); x[k] = o[k] = c.x; x[k + 1] = o[k + 1] = c.y; x[k + 2] = o[k + 2] = c.z } }
    this.k += ((this.light ? 1 : 0) - this.k) * Math.min(1, dt * 7); this.beam.material.uniforms.k.value = this.k; const F = this.k * 2.4, D = this.dir, sub = 2, hh = h / sub
    for (let z = 0; z < sub; z++) {
      for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) { const k = (j * M + i) * 3, a = (j * M + Math.min(M - 1, i + 1)) * 3, b = (j * M + Math.max(0, i - 1)) * 3, e = (Math.min(M - 1, j + 1) * M + i) * 3, f = (Math.max(0, j - 1) * M + i) * 3, ux = x[a] - x[b], uy = x[a + 1] - x[b + 1], uz = x[a + 2] - x[b + 2], wx = x[e] - x[f], wy = x[e + 1] - x[f + 1], wz = x[e + 2] - x[f + 2]; let nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l; const d = nx * D.x + ny * D.y + nz * D.z, p = F * d * Math.abs(d) * hh * hh; for (let y = 0; y < 3; y++) { const v = (x[k + y] - o[k + y]) * .9965; o[k + y] = x[k + y]; x[k + y] += v + (y === 0 ? nx : y === 1 ? ny : nz) * p } }
      for (let it = 0; it < 9; it++) {
        for (const [i, j] of pin) { const k = (j * M + i) * 3; c.set((i / (M - 1) - .5) * s, (.5 - j / (M - 1)) * s, 0).applyQuaternion(q).add(pos); x[k] = c.x; x[k + 1] = c.y; x[k + 2] = c.z }
        for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) { const k = (j * M + i) * 3; for (let w = 0; w < 4; w++) { const a = w === 0 ? i + 1 : w === 1 ? i : w === 2 ? i + 1 : i + 2, b = w === 0 ? j : w === 1 ? j + 1 : w === 2 ? j + 1 : j; if (a >= M || b >= M) continue; const R = w === 2 ? L * Math.SQRT2 : w === 3 ? L * 2 : L, e = (b * M + a) * 3, X = x[e] - x[k], Y = x[e + 1] - x[k + 1], Z = x[e + 2] - x[k + 2], l = Math.sqrt(X * X + Y * Y + Z * Z) || 1e-6; if (w === 3 && l > R * .75) continue; if (w < 3 && l < R) continue; const f = (l - (w === 3 ? R * .75 : R)) / l * (w === 3 ? .12 : .5); x[k] += X * f; x[k + 1] += Y * f; x[k + 2] += Z * f; x[e] -= X * f; x[e + 1] -= Y * f; x[e + 2] -= Z * f } }
      }
    }
    P.set(x); this.g.attributes.position.needsUpdate = true; this.g.computeVertexNormals(); return true
  }
  free() { free(this.obj); free(this.world) }
}
