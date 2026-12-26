// 液體的畫法：把粒子畫成球 → 抹平成一片連續的表面 → 算反光和深淺。另外有玻璃容器和金屬箍。
import * as THREE from 'three'
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js'

const ENV = `vec3 envc(vec3 d){ float h=d.y*.5+.5; vec3 c=mix(vec3(.05,.06,.085),vec3(.22,.28,.38),smoothstep(.1,.95,h));
  c+=vec3(1.,.93,.82)*4.5*smoothstep(.90,.95,dot(d,vec3(-.517,.646,.561))); c+=vec3(.6,.75,1.)*1.6*smoothstep(.82,.93,dot(d,vec3(.765,.27,-.585))); c+=vec3(1.)*1.7*smoothstep(.93,.97,dot(d,vec3(.15,.97,-.2))); return c; }`
const PRE = { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor }

export class Fluid {
  constructor(stage) {
    this.stage = stage; const f = stage.r.extensions.has('EXT_color_buffer_float') ? THREE.FloatType : THREE.HalfFloatType, o = { type: f, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, format: THREE.RGBAFormat }
    this.a = new THREE.WebGLRenderTarget(4, 4, o); this.b = new THREE.WebGLRenderTarget(4, 4, { ...o, depthBuffer: false }); this.c = new THREE.WebGLRenderTarget(4, 4, { ...o, depthBuffer: false }); this.t = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: false })
    const U = this.U = { R: { value: .1 }, H: { value: 1 }, k: { value: 1 } }, V = 'attribute float sp; uniform float R,H; varying float vZ,vS; void main(){ vec4 m=modelViewMatrix*vec4(position,1.); vZ=m.z; vS=sp; gl_Position=projectionMatrix*m; gl_PointSize=max(1.,R*H*projectionMatrix[1][1]/-m.z); }'
    this.mD = new THREE.ShaderMaterial({ uniforms: U, vertexShader: V, fragmentShader: 'uniform float R; uniform mat4 projectionMatrix; varying float vZ,vS; void main(){ vec2 c=gl_PointCoord*2.-1.; float r=dot(c,c); if(r>1.) discard; float z=vZ+sqrt(1.-r)*R; gl_FragDepth=(projectionMatrix[2][2]*z+projectionMatrix[3][2])/-z*.5+.5; gl_FragColor=vec4(z,vS,0.,1.); }' })
    this.mT = new THREE.ShaderMaterial({ uniforms: U, vertexShader: V, depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, fragmentShader: 'uniform float R,k; void main(){ vec2 c=gl_PointCoord*2.-1.; float r=dot(c,c); if(r>1.) discard; gl_FragColor=vec4(sqrt(1.-r)*R*k); }' })
    this.mB = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { m: { value: null }, dir: { value: new THREE.Vector2() }, w: { value: 1 }, dl: { value: .1 }, res: { value: new THREE.Vector2() } }, vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }',
      fragmentShader: `varying vec2 u; uniform sampler2D m; uniform vec2 dir,res; uniform float w,dl; void main(){ vec4 c=texture2D(m,u); if(c.x==0.){ gl_FragColor=vec4(0.); return; }
        float px=clamp(w/-c.x,1.,34.), W=1.; vec2 s=c.xy; for(int i=-9;i<=9;i++){ if(i==0) continue; float t=float(i)/9.; vec2 q=texture2D(m,u+dir*t*px/res).xy; if(q.x==0.||q.x>c.x+dl) continue; if(q.x<c.x-dl) q.x=c.x-dl*.35; float g=exp(-t*t*2.6); s+=q*g; W+=g; } gl_FragColor=vec4(s/W,0.,1.); }` })
    this.fs = new FullScreenQuad(this.mB); this.scene = new THREE.Scene(); this.pts = new THREE.Points(new THREE.BufferGeometry(), this.mD); this.pts.frustumCulled = false; this.scene.add(this.pts)
    const S = this.S = { d: { value: null }, th: { value: this.t.texture }, res: { value: new THREE.Vector2() }, px: { value: new THREE.Vector2() }, col: { value: new THREE.Color() }, ab: { value: new THREE.Vector3() }, body: { value: 1 }, metal: { value: 0 }, hot: { value: 0 }, cold: { value: 0 }, time: { value: 0 }, P: { value: new THREE.Matrix4() }, Vi: { value: new THREE.Matrix4() } }
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ ...PRE, depthWrite: true, uniforms: S, vertexShader: 'void main(){ gl_Position=vec4(position.xy,0.,1.); }',
      fragmentShader: `uniform sampler2D d,th; uniform vec2 res,px; uniform vec3 col,ab; uniform float body,metal,hot,cold,time; uniform mat4 P,Vi; ${ENV}
        float h3(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); } float n3(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
        vec3 vp(vec2 u,float z){ vec2 n=u*2.-1.; return vec3(-z*(n.x+P[2][0])/P[0][0],-z*(n.y+P[2][1])/P[1][1],z); }
        vec3 at(vec2 u){ return vp(u,texture2D(d,u).x); }
        void main(){ vec2 u=gl_FragCoord.xy/res; vec4 c=texture2D(d,u); if(c.x==0.) discard; vec3 p=vp(u,c.x);
          vec2 st=px*1.6; vec3 a=at(u+vec2(st.x,0.))-p,b=p-at(u-vec2(st.x,0.)),e=at(u+vec2(0.,st.y))-p,f=p-at(u-vec2(0.,st.y)); vec3 dx=abs(a.z)<abs(b.z)?a:b,dy=abs(e.z)<abs(f.z)?e:f; vec3 n=normalize(cross(dx,dy)); if(n.z<0.) n=-n;
          vec3 V=normalize(-p),r=mat3(Vi)*reflect(-V,n),wn=mat3(Vi)*n; float nv=max(dot(n,V),0.),F=.025+.975*pow(1.-nv,5.),T=texture2D(th,u).r; vec3 env=envc(r); vec3 o; float A;
          float li=.35+.65*max(dot(wn,vec3(-.42,.66,.62)),0.)+.25*max(wn.y,0.);
          if(metal>.5){ vec3 m=col*(env*1.1+.10); o=mix(m,env,pow(1.-nv,5.)); A=1.; }
          else { vec3 tr=exp(-ab*T*2.2); float g=dot(tr,vec3(.333)); vec3 wp=(Vi*vec4(p,1.)).xyz; float fo=smoothstep(.5,1.,c.y); float ed=smoothstep(.0,.055,T); vec3 rd=envc(mat3(Vi)*refract(-V,n,.75)); o=col*(1.-g)*(.32+.62*li)*body+rd*tr*col*.55+env*F*ed; A=clamp((1.-g)*.86+F*ed*.8+.06,0.,1.); o=mix(o,vec3(.75,.84,.9)*li,fo*.45); A=mix(A,1.,fo*.45); o*=ed; A*=ed;
            if(cold>0.){ float w=n3(wp*7.+vec3(0.,-time*.5,0.))*n3(wp*17.+vec3(time*.3,0.,0.)); o+=vec3(.8,.88,.95)*w*cold*li; A=min(1.,A+w*cold); }
            if(hot>0.){ float k=n3(wp*4.+time*.25)*.6+n3(wp*11.-time*.2)*.4; float q=smoothstep(.36,.66,k+c.y*.35); o=mix(vec3(.16,.03,.012)*(li+.4),vec3(1.9,.42,.05),q)+env*F*.3; A=1.; } }
          gl_FragDepth=(P[2][2]*p.z+P[3][2])/-p.z*.5+.5; gl_FragColor=vec4(o,A); }` })); this.quad.frustumCulled = false; this.quad.renderOrder = 2; this.quad.visible = false
  }
  setup(n, d, L) {
    const g = this.pts.geometry = new THREE.BufferGeometry(), b = this.buf = new THREE.InterleavedBuffer(new Float32Array(n * 4), 4); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute('position', new THREE.InterleavedBufferAttribute(b, 3, 0)); g.setAttribute('sp', new THREE.InterleavedBufferAttribute(b, 1, 3)); this.n = n; this.d = d; this.U.R.value = d * 1.02; this.U.k.value = .5
    const S = this.S; S.col.value.set(L.c); S.ab.value.set(...L.ab); S.body.value = L.body ?? 1; S.metal.value = L.metal ? 1 : 0; S.hot.value = L.hot ?? 0; S.cold.value = L.cold ?? 0; this.quad.visible = false
  }
  update(a) { if (!this.buf || a.length !== this.buf.array.length) return; this.buf.array.set(a); this.buf.needsUpdate = true; this.quad.visible = true }
  /** 每格主畫面之前先把液面算好 */
  prepass(time) {
    if (!this.quad.visible) return; const s = this.stage, r = s.r, cam = s.cam, D = r.getPixelRatio(), W = Math.round(s.w * D), H = Math.round(s.h * D), q = Math.min(1, 1150 / H), w = Math.round(W * q), h = Math.round(H * q); if (this.a.width !== w || this.a.height !== h) { for (const t of [this.a, this.b, this.c]) t.setSize(w, h); this.t.setSize(w >> 1, h >> 1) }
    const old = r.getRenderTarget(), ac = r.autoClear; r.autoClear = false; r.setClearColor(0, 0); cam.updateMatrixWorld(); this.U.H.value = h; this.pts.material = this.mD; r.setRenderTarget(this.a); r.clear(); r.render(this.scene, cam); this.U.H.value = h >> 1; this.pts.material = this.mT; r.setRenderTarget(this.t); r.clear(); r.render(this.scene, cam)
    const u = this.mB.uniforms, k = this.d * 1.9 * h * .5 * cam.projectionMatrix.elements[5]; u.res.value.set(w, h); u.dl.value = this.d * 2.2; let from = this.a, to = this.b; for (const [x, y, m] of [[1, 0, 1], [0, 1, 1], [1, 0, .7], [0, 1, .7], [1, 0, .35], [0, 1, .35]]) { u.m.value = from.texture; u.dir.value.set(x, y); u.w.value = k * m; r.setRenderTarget(to); this.fs.render(r); from = to; to = to === this.b ? this.c : this.b }
    r.setRenderTarget(old); r.autoClear = ac; const S = this.S; S.d.value = from.texture; S.res.value.set(W, H); S.px.value.set(1 / w, 1 / h); S.P.value.copy(cam.projectionMatrix); S.Vi.value.copy(cam.matrixWorld); S.time.value = time
  }
}

/** 玻璃容器：後半和前半分開畫，中間夾著液體 */
export function vessel(prof, obs, rings) {
  const g = new THREE.Group(), geo = new THREE.LatheGeometry(prof.map(([u, r]) => new THREE.Vector2(Math.max(0, r) + (r > .001 ? .012 : 0), u)), 96), v = 'varying vec3 n,v; void main(){ vec4 m=modelViewMatrix*vec4(position,1.); v=-m.xyz; n=normalMatrix*normal; gl_Position=projectionMatrix*m; }'
  const mk = (side, k, ro) => { const m = new THREE.Mesh(geo, new THREE.ShaderMaterial({ ...PRE, side, uniforms: { k: { value: k } }, vertexShader: v, fragmentShader: `varying vec3 n,v; uniform float k; ${ENV} void main(){ vec3 N=normalize(n),V=normalize(v); if(dot(N,V)<0.) N=-N; float e=1.-dot(N,V),F=.03+.6*pow(e,4.); vec3 r=inverseTransformDirection(reflect(-V,N),viewMatrix); vec3 c=(envc(r)*F+vec3(.35,.45,.55)*pow(e,3.)*.35)*k; gl_FragColor=vec4(c,clamp((.03+.3*pow(e,3.))*k,0.,1.)); }`.replace('void main', 'vec3 inverseTransformDirection(vec3 d,mat4 m){ return normalize((vec4(d,0.)*m).xyz); } void main') })); m.renderOrder = ro; g.add(m) }
  mk(THREE.BackSide, .6, 1); mk(THREE.FrontSide, 1, 5)
  const steel = new THREE.MeshStandardMaterial({ color: '#c3c8ce', metalness: 1, roughness: .32 }), dark = new THREE.MeshStandardMaterial({ color: '#4b525b', metalness: .9, roughness: .45 }), org = new THREE.MeshStandardMaterial({ color: '#e0601c', metalness: .1, roughness: .6 }), add = (G, m, y = 0) => { const q = new THREE.Mesh(G, m); q.position.y = y; q.castShadow = q.receiveShadow = true; g.add(q); return q }
  for (const [u, r, t = .03, c] of rings) add(new THREE.TorusGeometry(r + .02, t, 12, 96).rotateX(Math.PI / 2), c ? org : steel, u)
  const a = prof[0][0], b = prof.at(-1)[0]; for (const [y, s] of [[a, -1], [b, 1]]) { add(new THREE.CylinderGeometry(.16, .2, .07, 40), dark, y + s * .02); add(new THREE.CylinderGeometry(.075, .075, .16, 24), steel, y + s * .1); add(new THREE.CylinderGeometry(.115, .115, .035, 6), org, y + s * .16) }
  g.baf = new THREE.Group(); g.add(g.baf); g.setBaf = L => { g.baf.traverse(q => q.geometry?.dispose()); g.baf.clear(); for (const [u, r0, , r1, h] of L) { const q = new THREE.Mesh(new THREE.LatheGeometry([[r0, u - h], [r1, u - h], [r1, u + h], [r0, u + h], [r0, u - h]].map(p => new THREE.Vector2(...p)), 72), steel); q.castShadow = true; g.baf.add(q) } }; g.setBaf(obs); return g
}
/** 顆粒：有稜角的小石頭，一次畫完 */
export function pebbles(n, colors, rad) {
  const g = new THREE.IcosahedronGeometry(.5, 0), p = g.attributes.position, s = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { s.fromBufferAttribute(p, i); const h = Math.abs(Math.sin(Math.round(s.x * 50) * 12.9 + Math.round(s.y * 50) * 78.2 + Math.round(s.z * 50) * 37.7) * 43758.5) % 1; s.multiplyScalar(.96 + .3 * h); p.setXYZ(i, s.x, s.y, s.z) } g.computeVertexNormals()
  const m = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ roughness: .92, metalness: 0, flatShading: true }), n), c = new THREE.Color(); m.frustumCulled = false; m.castShadow = m.receiveShadow = true; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage)
  for (let i = 0; i < n; i++) { c.set(colors[Math.floor(i / n * colors.length + (Math.random() - .5) * .35 + colors.length) % colors.length]).multiplyScalar(.75 + .5 * Math.random()); m.setColorAt(i, c) } m.visible = false; return m
}
