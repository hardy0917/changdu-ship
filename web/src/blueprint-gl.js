// 藍圖的線稿渲染：用正投影把 3D 模型畫成編號／法線／深度，再從落差抽出線條。
// 每次縮放都重新畫看得到的範圍，所以放多大線都是清楚的。
import * as THREE from 'three'

const GV = `out vec3 vN; out vec2 vU; out vec3 vW; flat out float vH; uniform float h;
void main(){ vec4 p=vec4(position,1.); vec3 n=normal; float s=h;
#ifdef USE_INSTANCING
p=instanceMatrix*p; n=mat3(instanceMatrix)*n; s+=float(gl_InstanceID)*.61803;
#endif
vec4 w=modelMatrix*p; vW=w.xyz; vN=normalMatrix*n; vU=uv; vH=fract(s*.7548777+.13); gl_Position=projectionMatrix*viewMatrix*w; }`
const GF = `precision highp float; layout(location=0) out vec4 g0; layout(location=1) out vec4 g1;
in vec3 vN; in vec2 vU; in vec3 vW; flat in float vH; uniform vec2 id; uniform vec4 clip; uniform float solid;
#ifdef MAP
uniform sampler2D map;
#endif
void main(){ if(dot(vec4(vW,1.),clip)>0.) discard; vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n; float t=.5;
#ifdef MAP
t=pow(dot(texture(map,vU).rgb,vec3(.3,.59,.11)),.4545);
#endif
g0=vec4(n*.5+.5,t); g1=vec4(id,vH,gl_FrontFacing||solid<.5?.5:1.); }`

const QV = 'out vec2 uv0; void main(){ uv0=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }'
/** 線條強度 r、實體填色 g、選取 b、剖到的實心 a */
const EF = `precision highp float; precision highp sampler2D; in vec2 uv0; out vec4 o; uniform sampler2D a,b,d; uniform vec2 px; uniform vec4 box,org; uniform float dz,pw,w,hz,cut,far; uniform vec2 sel,hov;
vec2 C(vec2 q){ return clamp(q,box.xy,box.zw); }
float I(vec4 v){ return v.a<.25?-1.:floor(v.r*255.+.5)+floor(v.g*255.+.5)*256.; }
float D(vec2 q){ return textureLod(d,C(q),0.).r*dz; }
float in2(float i,vec2 r){ return step(r.x-.5,i)*step(i,r.y+.5); }
void main(){ vec2 q=uv0, e=px*w; vec4 g=textureLod(a,q,0.), k=textureLod(b,q,0.); float i=I(k), c=D(q);
 vec2 X=vec2(e.x,0.),Y=vec2(0.,e.y); float l=D(q-X),r=D(q+X),u=D(q+Y),n=D(q-Y);
 float lap=max(abs(l+r-2.*c),abs(u+n-2.*c))/(pw*w); vec4 gl=textureLod(a,C(q-X),0.),gr=textureLod(a,C(q+X),0.),gu=textureLod(a,C(q+Y),0.),gn=textureLod(a,C(q-Y),0.); vec4 kr=textureLod(b,C(q+X),0.),ku=textureLod(b,C(q+Y),0.);
 float jump=max(abs(l-r),abs(u-n)); float ed=smoothstep(2.5,7.,lap)*(.5+.5*smoothstep(.004,.03,jump/dz));
 vec3 N0=gl.xyz*2.-1.,N1=gr.xyz*2.-1.,N2=gu.xyz*2.-1.,N3=gn.xyz*2.-1.; float en=smoothstep(.05,.28,max(1.-dot(N0,N1),1.-dot(N2,N3)))*step(.25,k.a);
 float eh=max(step(.006,abs(k.b-kr.b)),step(.006,abs(k.b-ku.b)))*step(.25,k.a); float et=smoothstep(.07,.45,abs(gl.a-gr.a)+abs(gu.a-gn.a));
 float ep=0.,s=in2(i,sel),h=in2(i,hov),sn=s,hn=h; for(int m=0;m<8;m++){ float t=float(m)*.7854; float j=I(textureLod(b,C(q+vec2(cos(t),sin(t))*e*1.35),0.)); ep=max(ep,step(.5,abs(j-i))); sn=max(sn,in2(j,sel)); hn=max(hn,in2(j,hov)); }
 float deep=k.a<.25?1.:mix(1.,.5,smoothstep(.0,1.,c/dz*far)); float back=step(.75,k.a)*cut;
 float L=max(max(ep,ed),max(max(eh*.5,en*.42),et*.2)*(1.-back));
 vec2 sh=org.xy+uv0*org.zw; float st=abs(fract((sh.x+sh.y)*hz)-.5); back*=smoothstep(.27,.40,st);
 float sm=max(s,(sn-s)*.99), hm=max(h,hn-h); o=vec4(max(L*deep,back*.6),step(.25,k.a)*(.35+.65*clamp(g.z*2.-1.,0.,1.))*deep,max(sm,hm*.5),k.a<.25?0.:1.); }`
const FF = `precision highp float; in vec2 uv0; out vec4 o; uniform sampler2D t; uniform vec2 res; uniform vec4 now,was; uniform vec2 sheet; uniform float dpr;
uniform vec3 paper,ink,desk,mark;
float grid(vec2 p,float g,float z){ vec2 f=abs(fract(p/g+.5)-.5)*g*z; return 1.-smoothstep(.35,1.05,min(f.x,f.y)); }
void main(){ vec2 s=vec2(uv0.x,1.-uv0.y)*res; vec2 p=(s-now.xy)/now.z; vec2 v=(p*was.z+was.xy)/res; v.y=1.-v.y; vec2 q=.25/(res*dpr);
 vec4 m=vec4(0.); if(all(greaterThan(v,vec2(0.)))&&all(lessThan(v,vec2(1.)))) { m=(textureLod(t,v+q,0.)+textureLod(t,v-q,0.)+textureLod(t,v+vec2(q.x,-q.y),0.)+textureLod(t,v+vec2(-q.x,q.y),0.))*.25; m.r*=1.-.5*smoothstep(.3,.7,textureLod(t,v,3.6).r); }
 float in1=step(0.,p.x)*step(0.,p.y)*step(p.x,sheet.x)*step(p.y,sheet.y); vec3 c=paper; vec2 uvp=p/sheet-.5; c*=1.05-.22*dot(uvp,uvp);
 float g1=grid(p,10.,now.z)*smoothstep(5.,9.,10.*now.z)*.05+grid(p,50.,now.z)*.09; c=mix(c,ink,g1*(1.-m.a*.85));
 c=mix(c,ink,m.g*.115); c=mix(c,mark,step(.75,m.b)*m.a*.34+step(.25,m.b)*step(m.b,.75)*m.a*.16); vec3 li=mix(ink,mark,smoothstep(.3,.9,m.b)); c=mix(c,li,clamp(max(m.r,step(.8,m.b)*(1.-m.a)),0.,1.)*.94);
 c=mix(desk,c,in1); o=vec4(c,1.); }`

export const NONE = new THREE.Vector4(0, 0, 0, -1)
const B3 = new THREE.Box3(), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false
const qs = new THREE.Scene().add(quad), qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1)
const col = h => new THREE.Vector3(...[1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255))
const mrt = depth => { const t = new THREE.WebGLRenderTarget(4, 4, { count: 2, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false }); if (depth) t.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType); return t }

export class Lines {
  constructor(stage) {
    this.stage = stage; this.r = stage.r; this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = false; this.cam = new THREE.OrthographicCamera(); this.cam.matrixAutoUpdate = false
    this.clip = { value: NONE.clone() }; this.g = mrt(true); this.small = mrt(false); this.line = new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.skins = new Map()
    const M = (f, u) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, vertexShader: u.vp ? EV : QV, fragmentShader: f, uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])) })
    this.edge = M(EF, { vp: new THREE.Vector4(0, 0, 1, 1), a: this.g.textures[0], b: this.g.textures[1], d: this.g.depthTexture, px: new THREE.Vector2(), box: new THREE.Vector4(), org: new THREE.Vector4(), dz: 1, pw: 1, w: 1, hz: 1, cut: 0, far: 1, sel: new THREE.Vector2(-9, -9), hov: new THREE.Vector2(-9, -9) })
    this.fin = M(FF, { t: this.line.texture, res: new THREE.Vector2(), now: new THREE.Vector4(), was: new THREE.Vector4(), sheet: new THREE.Vector2(), dpr: 1, paper: col('#134a86'), ink: col('#eaf3ff'), desk: col('#081a30'), mark: col('#ff8a4a') })
  }
  size(w, h) {      // 每個 CSS 像素至少畫兩格，線條才平順
    const k = `${w},${h},${this.r.getPixelRatio()}`; if (k === this.key) return; this.key = k; this.w = w; this.h = h; let s = this.r.getPixelRatio(); if (s < 1.75) s *= 2; s = Math.min(s, Math.sqrt(9e6 / (w * h))); this.s = s
    const W = Math.round(w * s), H = Math.round(h * s); this.g.setSize(W, H); this.line.setSize(W, H)
  }
  /** 給模型套上藍圖用的材質；共用幾何與矩陣。編號 = 模型序號 × 64 + 零件序號 */
  skin(o) {
    let k = this.skins.get(o); if (!k) { k = { i: this.skins.size + 1, n: 0, grp: new THREE.Group(), parts: [], list: [] }; k.grp.matrixAutoUpdate = false; this.skins.set(o, k); this.scene.add(k.grp) }
    for (; k.n < o.objs.length; k.n++) {
      const q = o.objs[k.n]; let p = k.parts.indexOf(q.part); if (p < 0) p = k.parts.push(q.part) - 1; const id = k.i * 64 + p
      for (const m of q.meshes) {
        if (m.material.name === 'field') continue; const map = m.material.map ?? null
        const mat = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, vertexShader: GV, fragmentShader: GF, defines: map ? { MAP: 1 } : {}, uniforms: { id: { value: new THREE.Vector2((id & 255) / 255, (id >> 8) / 255) }, h: { value: k.list.length * .37 + 1 }, clip: this.clip, solid: { value: 0 }, map: { value: map } } }); let c
        if (m.isInstancedMesh) { c = new THREE.InstancedMesh(m.geometry, mat, 0); c.instanceMatrix = m.instanceMatrix; c.count = m.count; c.boundingSphere = m.boundingSphere } else c = new THREE.Mesh(m.geometry, mat)
        c.matrixAutoUpdate = c.matrixWorldAutoUpdate = false; c.matrixWorld = m.matrixWorld; c.userData.o = q; c.userData.clear = m.material.userData.clear; k.grp.add(c); k.list.push(c)
      }
    }
    return k
  }
  ids(o, part) { const k = this.skins.get(o); if (!k) return [-9, -9]; if (part == null) return [k.i * 64, k.i * 64 + 63]; const p = k.parts.indexOf(part); return p < 0 ? [-9, -9] : [k.i * 64 + p, k.i * 64 + p] }
  who(n) { const i = n >> 6; for (const [o, k] of this.skins) if (k.i === i) return { model: o, part: k.parts[n & 63] }; return null }
  pose(v) {
    const on = new Set(); for (const it of v.items) { const o = it.o; if (!o.ready) continue; const k = this.skin(o); on.add(k); if (o.root.position.x !== it.x) o.moveTo(it.x); o.pose(it.e, it.cut, 0, it.inside); o.root.updateMatrixWorld(true); const glass = v.glass ?? true; for (const c of k.list) { c.visible = c.userData.o.grp.visible && (glass || !c.userData.clear); c.material.uniforms.solid.value = v.clip && c.visible && this.crosses(c, v.clip) ? 1 : 0 } }
    for (const k of this.skins.values()) k.grp.visible = on.has(k); this.clip.value.copy(v.clip ?? NONE)
  }
  /** 剖切面有沒有切過這個物件 (沒切到的只是遠處的牆，不能畫剖面線) */
  crosses(c, p) { const g = c.isInstancedMesh ? c : c.geometry; if (!g.boundingBox) g.computeBoundingBox(); const b = B3.copy(g.boundingBox).applyMatrix4(c.matrixWorld); return b.min.x < -p.w && b.max.x > -p.w }
  /** 把某張視圖裡 (x0,y0)-(x1,y1) 的範圍 (視圖座標，模型單位，y 往上) 對到鏡頭 */
  aim(v, x0, y0, x1, y1) {
    const c = this.cam, R = v.R; c.left = x0; c.right = x1; c.bottom = y0; c.top = y1; c.near = 0; c.far = R * 2; c.updateProjectionMatrix()
    c.matrix.makeBasis(v.r, v.u, v.d); c.matrix.setPosition(v.c.x + v.d.x * R, v.c.y + v.d.y * R, v.c.z + v.d.z * R); c.matrixWorld.copy(c.matrix); c.matrixWorldInverse.copy(c.matrix).invert()
  }
  /** 這個視圖在畫面上的可見範圍；看不到就回 null */
  clipRect(v, T, W, H) { const x0 = Math.max(0, v.x * T.z + T.x), y0 = Math.max(0, v.y * T.z + T.y), x1 = Math.min(W, (v.x + v.w) * T.z + T.x), y1 = Math.min(H, (v.y + v.h) * T.z + T.y); return x1 - x0 < 2 || y1 - y0 < 2 ? null : [x0, y0, x1, y1] }
  draw(views, T, W, H, geom) {
    const r = this.r, s = this.s, old = r.getClearAlpha(); r.setClearColor(0, 0); if (geom) { this.g.scissorTest = false; r.setRenderTarget(this.g); r.clear() }
    this.line.scissorTest = false; r.setRenderTarget(this.line); r.clear()
    for (const v of views) {
      const q = this.clipRect(v, T, W, H); if (!q || !v.items.some(i => i.o.ready)) continue
      const X0 = Math.round(q[0] * s), X1 = Math.round(q[2] * s), Y0 = Math.round((this.h - q[3]) * s), Y1 = Math.round((this.h - q[1]) * s), w = X1 - X0, h = Y1 - Y0; if (w < 2 || h < 2) continue
      const cx = v.x + v.w / 2, cy = v.y + v.h / 2, sx = p => ((p / s - T.x) / T.z - cx) / v.s, sy = p => -(((this.h - p / s) - T.y) / T.z - cy) / v.s, x0 = sx(X0), x1 = sx(X1), y0 = sy(Y0), y1 = sy(Y1)
      if (geom) { this.g.viewport.set(X0, Y0, w, h); this.g.scissor.set(X0, Y0, w, h); this.g.scissorTest = true; this.pose(v); this.aim(v, x0, y0, x1, y1); r.setRenderTarget(this.g); r.render(this.scene, this.cam) }
      const u = this.edge.uniforms, GW = this.g.width, GH = this.g.height; u.px.value.set(1 / GW, 1 / GH); u.box.value.set((X0 + .5) / GW, (Y0 + .5) / GH, (X1 - .5) / GW, (Y1 - .5) / GH); u.org.value.set((0 / s - T.x) / T.z, (T.y - this.h) / T.z, this.w / T.z, this.h / T.z); u.dz.value = v.R * 2; u.pw.value = 1 / (v.s * T.z * s); u.w.value = Math.max(1, s / 2); u.hz.value = 2 ** Math.round(Math.log2(T.z / 6)); u.cut.value = v.clip ? 1 : 0; u.far.value = v.far ?? 1
      this.line.viewport.set(X0, Y0, w, h); this.line.scissor.set(X0, Y0, w, h); this.line.scissorTest = true; r.setRenderTarget(this.line); this.edgeQuad(X0, Y0, w, h)
    }
    r.setRenderTarget(null); r.setClearAlpha(old)
  }
  edgeQuad(X0, Y0, w, h) {      // 四邊形的 uv 要對到整張畫布
    const GW = this.g.width, GH = this.g.height, ac = this.r.autoClear; this.edge.uniforms.vp.value.set(X0 / GW, Y0 / GH, w / GW, h / GH); quad.material = this.edge; this.r.autoClear = false; this.r.render(qs, qc); this.r.autoClear = ac
  }
  present(T, was, sheet) { const u = this.fin.uniforms, r = this.r; u.res.value.set(this.w, this.h); u.now.value.set(T.x, T.y, T.z, 0); u.was.value.set(was.x, was.y, was.z, 0); u.sheet.value.set(sheet.w, sheet.h); u.dpr.value = r.getPixelRatio(); quad.material = this.fin; r.setRenderTarget(null); r.render(qs, qc) }
  /** 畫面上這一點是哪個零件 */
  pick(x, y) { const b = new Uint8Array(4), s = this.s; if (x < 0 || y < 0 || x >= this.w || y >= this.h) return null; this.r.readRenderTargetPixels(this.g, Math.floor(x * s), Math.floor((this.h - y) * s), 1, 1, b, undefined, 1); return b[3] < 60 ? null : this.who(b[0] + b[1] * 256) }
  /** 先用小圖看每個零件露在哪裡，引線才會指對地方。回傳 編號 → [x, y] (視圖座標) */
  probe(v, byModel) {
    const W = Math.min(900, Math.round(v.w * 1.4)), H = Math.max(8, Math.round(W * v.h / v.w)), hw = v.w / v.s / 2, hh = v.h / v.s / 2, r = this.r; if (this.small.width !== W || this.small.height !== H) this.small.setSize(W, H)
    r.setClearColor(0, 0); this.pose(v); this.aim(v, -hw, -hh, hw, hh); r.setRenderTarget(this.small); r.clear(); r.render(this.scene, this.cam); const B = new Uint8Array(W * H * 4); r.readRenderTargetPixels(this.small, 0, 0, W, H, B, undefined, 1); r.setRenderTarget(null)
    const id = i => B[i * 4 + 3] < 60 ? -1 : byModel ? (B[i * 4] + B[i * 4 + 1] * 256) >> 6 : B[i * 4] + B[i * 4 + 1] * 256, S = new Map()
    for (let i = 0; i < W * H; i++) { const k = id(i); if (k < 0) continue; let q = S.get(k); if (!q) S.set(k, q = { n: 0, x: 0, y: 0, b: -1e9, p: null }); q.n++; q.x += i % W; q.y += Math.floor(i / W) }
    for (let y = 3; y < H - 3; y++) for (let x = 3; x < W - 3; x++) { const i = y * W + x, k = id(i); if (k < 0) continue; const q = S.get(k); let c = 0; for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [-3, 0], [3, 0], [0, -3], [0, 3]]) if (id(i + dx + dy * W) === k) c++; const g = c * 4 - Math.hypot(x - q.x / q.n, y - q.y / q.n) * 60 / W; if (g > q.b) { q.b = g; q.p = [x, y] } }
    const out = new Map(); for (const [k, q] of S) if (q.p && q.n > 5) { const w = byModel ? [...this.skins].find(e => e[1].i === k)[0].code : this.who(k)?.part; out.set(w, { x: (q.p[0] / W * 2 - 1) * hw, y: (q.p[1] / H * 2 - 1) * hh, n: q.n / (W * H) }) } return out
  }
}
const EV = 'uniform vec4 vp; out vec2 uv0; void main(){ uv0=vp.xy+(position.xy*.5+.5)*vp.zw; gl_Position=vec4(position.xy,0.,1.); }'
