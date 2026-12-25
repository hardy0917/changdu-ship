import * as THREE from 'three'
import { MODULES, CFG } from './ship.js'
const X = Object.fromEntries(MODULES.map(m => [m.id, m.x]))
export class Flows {
  constructor(scene) { this.g = new THREE.Group(); scene.add(this.g); this.t = { value: 0 }; this.op = { value: 0 } }
  set(flow, offs = {}) {
    this.g.traverse(o => o.geometry?.dispose()); this.g.clear(); this.flow = flow; if (!flow) return
    const mat = new THREE.ShaderMaterial({ transparent: true, depthTest: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, uniforms: { c: { value: new THREE.Color(flow.color) }, t: this.t, o: this.op },
      vertexShader: 'attribute float s; varying float v; void main(){ v=s; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: 'uniform vec3 c; uniform float t,o; varying float v; void main(){ float f=fract(v/26.-t*.55); float a=.2+.8*smoothstep(.45,.98,f)*step(f,.985); gl_FragColor=vec4(c*a*1.25,a)*o; }' })
    const from = [...new Set(flow.routes.map(([a]) => a.m))]; flow.routes.forEach(([a, b], k) => { [0, 120, 240].forEach((da, j) => {
      const A = (-50 + da + (CFG.fan ? from.indexOf(a.m) * CFG.fan : k * 7)) * Math.PI / 180, wing = b.m === 'M10', B = wing ? (45 + 90 * ((k * 3 + j) % 4)) * Math.PI / 180 : A, sw = wing ? -9 : 0      // 進散熱翼時沿四片翼面走
      const P = (x, r) => new THREE.Vector3(x, r * Math.cos(A), -r * Math.sin(A)), Q = (x, r) => new THREE.Vector3(x, r * Math.cos(B), -r * Math.sin(B)), xa = X[a.m] + (a.x ?? 0) + (offs[a.m] ?? 0), xb = X[b.m] + (b.x ?? 0) + (offs[b.m] ?? 0), d = Math.sign(xb - xa) || 1, q = 2.6, bd = Math.min(9, Math.abs(xb - xa) * .4)
      const c = new THREE.CurvePath(); c.add(new THREE.LineCurve3(P(xa, a.r), P(xa, Math.min(a.r, 12)))); c.add(new THREE.QuadraticBezierCurve3(P(xa, Math.min(a.r, 12)), P(xa, q), P(xa + d * bd, q))); c.add(new THREE.LineCurve3(P(xa + d * bd, q), Q(xb - d * bd, q))); c.add(new THREE.QuadraticBezierCurve3(Q(xb - d * bd, q), Q(xb, q), Q(xb, Math.min(b.r, 12)))); c.add(new THREE.LineCurve3(Q(xb, Math.min(b.r, 12)), Q(xb + sw, b.r)))
      const L = c.getLength(), N = 120, G = new THREE.TubeGeometry(c, N, .62, 8), uv = G.attributes.uv, s = new Float32Array(uv.count); for (let i = 0; i < s.length; i++) s[i] = uv.getX(i) * L; G.setAttribute('s', new THREE.BufferAttribute(s, 1)); const m = new THREE.Mesh(G, mat); m.frustumCulled = false; this.g.add(m)
      for (const [p, r] of [[Q(xb + sw, b.r), 1.5], [P(xa, a.r), 1.1]]) { const e = new THREE.SphereGeometry(r, 14, 10); e.setAttribute('s', new THREE.BufferAttribute(new Float32Array(e.attributes.position.count).fill(25), 1)); const w = new THREE.Mesh(e, mat); w.position.copy(p); this.g.add(w) }
    }) })
  }
}
