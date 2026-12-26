import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { EffectComposer, RenderPass, EffectPass, Effect, BloomEffect, ToneMappingEffect, ToneMappingMode, SMAAEffect, SMAAPreset, VignetteEffect } from 'postprocessing'
import { N8AOPostPass } from 'n8ao'

const maskMat = r => new THREE.ShaderMaterial({ side: THREE.DoubleSide, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
  vertexShader: 'void main(){ vec4 p=vec4(position,1.);\n#ifdef USE_INSTANCING\np=instanceMatrix*p;\n#endif\ngl_Position=projectionMatrix*modelViewMatrix*p; }', fragmentShader: `void main(){ gl_FragColor=vec4(${r ? '1.,0.' : '0.,1.'},0.,1.); }` })

/** 選取外框＋壓暗其餘＋系統流線疊圖 */
class FocusEffect extends Effect {
  constructor(mask, over) {
    super('Focus', `uniform sampler2D mask, over; uniform float dim, odim; uniform vec2 px; uniform vec3 ink;
    void mainImage(const in vec4 c, const in vec2 uv, out vec4 o){
      vec2 m=texture2D(mask,uv).rg; vec2 d=vec2(0.);
      for(int i=0;i<12;i++){ float a=float(i)*.5236; d=max(d,texture2D(mask,uv+vec2(cos(a),sin(a))*px*2.2).rg); }
      vec3 k=c.rgb; float g=dot(k,vec3(.3,.6,.1)); k=mix(k,mix(vec3(g),k,.35)*.26/(1.+g*.9),dim*(1.-m.r)); k=mix(k,mix(vec3(g),k,.3)*.34,odim);
      k*=1.+.18*m.g; float e=clamp(d.r-m.r,0.,1.), h=clamp(d.g-m.g,0.,1.); k=mix(k,ink*1.9,max(e,h*.75));
      vec4 v=texture2D(over,uv); k=k*(1.-clamp(v.a,0.,1.)*.75)+v.rgb; o=vec4(k,c.a); }`,
      { uniforms: new Map([['mask', new THREE.Uniform(mask)], ['over', new THREE.Uniform(over)], ['dim', new THREE.Uniform(0)], ['odim', new THREE.Uniform(0)], ['px', new THREE.Uniform(new THREE.Vector2())], ['ink', new THREE.Uniform(new THREE.Color('#ff5a1f'))]]) })
  }
}

export class Stage {
  constructor(canvas) {
    const r = this.r = new THREE.WebGLRenderer({ canvas, powerPreference: 'high-performance', antialias: false, stencil: false }); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.shadowMap.autoUpdate = false; r.toneMapping = THREE.NoToneMapping
    this.max = Math.min(devicePixelRatio, 2, Math.max(1, Math.sqrt(5.6e6 / (innerWidth * innerHeight)))); this.lv = 0; this.q = { dpr: this.max, ao: true }; r.setPixelRatio(this.q.dpr); r.debug.checkShaderErrors = import.meta.env.DEV
    this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(32, 1, .1, 5000); this.cam.position.set(200, 200, 700)
    const c = this.ctl = new OrbitControls(this.cam, canvas); c.enableDamping = true; c.dampingFactor = .07; c.rotateSpeed = .55; c.zoomSpeed = .9; c.zoomToCursor = true; c.maxPolarAngle = Math.PI * .97
    // 燈光：左前上方主光、右後冷光
    this.key = new THREE.DirectionalLight('#fff3e2', 3.4); this.key.castShadow = true; this.key.shadow.mapSize.set(4096, 4096); this.key.shadow.bias = -.0004; this.key.shadow.normalBias = .02; this.keyDir = new THREE.Vector3(-.42, .66, .62).normalize()
    this.rim = new THREE.DirectionalLight('#c3d4f5', .9); this.rimDir = new THREE.Vector3(.55, .25, -.8).normalize(); this.scene.add(this.key, this.key.target, this.rim, this.rim.target)
    this.pts = [0, 1, 2, 3].map(() => { const l = new THREE.PointLight('#fff', 0, 0, 1.4); this.scene.add(l); return l })
    this.env(); this.sky()
    this.mask = new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false }); this.over = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 }); this.pickRT = new THREE.WebGLRenderTarget(1, 1); this.overScene = new THREE.Scene(); this.pickScene = new THREE.Scene(); this.pickScene.background = null
    this.mSel = maskMat(1); this.mHov = maskMat(0); this.maskScene = new THREE.Scene()
    const cp = this.cp = new EffectComposer(r, { frameBufferType: THREE.HalfFloatType, multisampling: 4 }); this.rp = new RenderPass(this.scene, this.cam); cp.addPass(this.rp)
    const ao = this.ao = new N8AOPostPass(this.scene, this.cam, 4, 4); ao.renderTransparency = r => this.clearParts(r); Object.assign(ao.configuration, { screenSpaceRadius: true, aoRadius: 40, distanceFalloff: .25, intensity: 2.6, halfRes: true, depthAwareUpsampling: true, gammaCorrection: false }); ao.setQualityMode('Medium'); cp.addPass(ao)
    this.focus = new FocusEffect(this.mask.texture, this.over.texture); this.bloom = new BloomEffect({ intensity: .75, luminanceThreshold: 1.05, luminanceSmoothing: .3, mipmapBlur: true, radius: .72 })
    this.tone = new ToneMappingEffect({ mode: ToneMappingMode.AGX }); cp.addPass(new EffectPass(this.cam, this.bloom)); cp.addPass(new EffectPass(this.cam, this.focus, this.tone, new Grade(), new VignetteEffect({ darkness: .42, offset: .32 }))); cp.addPass(new EffectPass(this.cam, new SMAAEffect({ preset: SMAAPreset.MEDIUM })))
    this.shift = new THREE.Vector4(); this.focusC = new THREE.Vector3(); this.shadowDirty = 2; this.resize()
  }
  env() {
    const s = new THREE.Scene(), g = new THREE.SphereGeometry(50, 32, 16)
    s.add(new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: 'varying vec3 p; void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 p; void main(){ float h=p.y*.5+.5; vec3 c=mix(vec3(.10,.11,.14),vec3(.30,.36,.46),smoothstep(.1,.95,h)); gl_FragColor=vec4(c,1.); }' })))
    const box = (x, y, z, w, h, c, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m) }
    box(-24, 30, 26, 26, 12, '#fff1dd', 7); box(34, 12, -26, 18, 26, '#a9c4ff', 2.2); box(0, -36, 6, 40, 10, '#44546e', 1.1); box(6, 38, -8, 40, 5, '#ffffff', 3)
    const pm = new THREE.PMREMGenerator(this.r); this.scene.environment = pm.fromScene(s, .02).texture; this.scene.environmentIntensity = .85
  }
  sky() {
    this.skyU = { paper: { value: 0 }, asp: { value: 1 } }
    const m = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: this.skyU,
      vertexShader: 'varying vec3 p; void main(){ p=position; vec4 q=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.); gl_Position=q.xyww; }',
      fragmentShader: `varying vec3 p; uniform float paper; float h(vec3 q){ q=fract(q*.1031); q+=dot(q,q.zyx+31.32); return fract((q.x+q.y)*q.z); }
      float n(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z); }
      float f(vec3 q){ return n(q)*.5+n(q*2.1)*.25+n(q*4.3)*.125+n(q*8.7)*.0625+n(q*17.)*.03; }
      vec3 stars(vec3 d,float s,float t){ vec3 q=d*s,i=floor(q); float r=h(i); if(r<t) return vec3(0.); vec3 o=vec3(h(i+3.),h(i+7.),h(i+11.))*.6+.2; float l=length(q-i-o); float b=pow((r-t)/(1.-t),4.)*3.+.25; vec3 c=mix(vec3(1.,.82,.64),vec3(.72,.84,1.),h(i+19.)); return c*b*smoothstep(.16,.02,l); }
      void main(){ vec3 d=normalize(p); vec3 ax=normalize(vec3(.25,.86,.42)); float b=exp(-pow(dot(d,ax)*3.1,2.)); float w=f(d*3.2+4.), v=f(d*7.+9.);
        vec3 c=mix(vec3(.010,.013,.021),vec3(.022,.029,.043),smoothstep(-.7,.6,d.y))+vec3(.05,.06,.09)*b*w*2.+vec3(.11,.075,.055)*b*pow(w,3.)*3.; c*=1.-.75*b*smoothstep(.42,.62,v);
        c+=stars(d,90.,.985)*(.35+b*.4)+stars(d,190.,.978-.03*b)*.3+stars(d,38.,.992)*.9;
        vec3 pp=mix(vec3(.50,.515,.52),vec3(.72,.725,.70),smoothstep(-.5,.7,d.y)); gl_FragColor=vec4(mix(c,pp,paper),1.); }` }))
    m.renderOrder = -10; m.frustumCulled = false; this.scene.add(this.skyM = m)
  }
  setLights(list, origin, k = 1) { this.pts.forEach((l, i) => { const q = list?.[i]; l.visible = true; if (!q) { l.intensity = 0; return } l.position.set(q.p[0], q.p[2], -q.p[1]).add(origin); l.color.set(q.color); l.decay = 1.4; l.distance = q.reach * 5; l.intensity = k * q.power * 2.1 * Math.pow(q.reach, 1.4) }) }
  frameLight(c, R) {      // 主光陰影範圍貼合目前焦點
    this.key.position.copy(c).addScaledVector(this.keyDir, R * 3); this.key.target.position.copy(c); this.rim.position.copy(c).addScaledVector(this.rimDir, R * 3); this.rim.target.position.copy(c)
    const s = this.key.shadow.camera; s.left = s.bottom = -R; s.right = s.top = R; s.near = R * .5; s.far = R * 6; s.updateProjectionMatrix(); this.key.shadow.normalBias = R * .0011; this.key.target.updateMatrixWorld(); this.rim.target.updateMatrixWorld(); this.shadowDirty = 2
  }
  resize() {
    const w = innerWidth, h = innerHeight; this.w = w; this.h = h; this.cp.setSize(w, h); this.cam.aspect = w / h; const d = this.r.getPixelRatio(), W = Math.round(w * d), H = Math.round(h * d); this._mk = 1; this.mask.setSize(W, H); this.over.setSize(W, H); this.focus.uniforms.get('px').value.set(d / W, d / H).multiplyScalar(1); this.offset()
  }
  /** 讓畫面主體落在面板以外的可視區中央 */
  setFree(l, t, r, b) { this.shift.set(l, t, r, b); this.offset() }
  offset() { const { x: l, y: t, z: r, w: b } = this.shift; this.cam.setViewOffset(this.w, this.h, (r - l) / 2, (b - t) / 2, this.w, this.h); this.cam.updateProjectionMatrix() }
  /** Blender 視角 → 距離 (確保水平/垂直都裝進可視區) */
  dist(v) { const hf = Math.tan(v.fov * Math.PI / 360), vf = hf * 760 / 1280, H = Math.tan(this.cam.fov * Math.PI / 360), W = H * this.w / this.h, s = this.shift; return v.dist * Math.max(hf / (W * (this.w - s.x - s.z) / this.w), vf / (H * (this.h - s.y - s.w) / this.h)) }
  drawMask(sel, hov) {
    if (!sel.length && !hov.length) { if (!this._mk) return; this._mk = 0 } else this._mk = 1
    const r = this.r, old = r.getRenderTarget(); r.setRenderTarget(this.mask); r.setClearColor(0, 0); r.clear()
    if (sel.length || hov.length) { const ac = r.autoClear; r.autoClear = false; for (const [list, mat] of [[hov, this.mHov], [sel, this.mSel]]) if (list.length) { for (const p of list) { p._m = p.material; p.material = mat; p._par = p.parent; this.maskScene.children.push(p) } r.render(this.maskScene, this.cam); for (const p of list) p.material = p._m; this.maskScene.children.length = 0 } r.autoClear = ac }
    r.setRenderTarget(old)
  }
  drawOver(on) { const r = this.r; if (!on && !this._ov) return; this._ov = on; r.setRenderTarget(this.over); r.setClearColor(0, 0); r.clear(); if (on) r.render(this.overScene, this.cam); r.setRenderTarget(null) }
  pick(x, y) {
    const r = this.r, c = this.cam, o = { ...c.view }; const fx = o.offsetX ?? 0, fy = o.offsetY ?? 0; c.setViewOffset(this.w, this.h, x + fx, y + fy, 1, 1); c.updateMatrixWorld()
    r.setRenderTarget(this.pickRT); r.setClearColor(0, 0); r.clear(); r.render(this.pickScene, c); const b = new Uint8Array(4); r.readRenderTargetPixels(this.pickRT, 0, 0, 1, 1, b); r.setRenderTarget(null); c.setViewOffset(this.w, this.h, fx, fy, this.w, this.h); c.updateProjectionMatrix(); return b[2] ? b[0] + b[1] * 256 : 0
  }
  render(dt) {
    const c = this.cam, d = c.position.distanceTo(this.ctl.target); c.near = Math.max(.01, d * .012); c.far = d * 12 + 1500; c.updateProjectionMatrix(); this.skyM.position.copy(c.position)
    if (this.shadowDirty > 0) { this.r.shadowMap.needsUpdate = true; this.shadowDirty-- }
    // 位置每格只算一次，看不到的整棵跳過（原本每格會重算四、五次）
    const S = this.scene, walk = o => { if (!o.visible) return; if (o.matrixAutoUpdate) o.updateMatrix(); if (o.parent) o.matrixWorld.multiplyMatrices(o.parent.matrixWorld, o.matrix); else o.matrixWorld.copy(o.matrix); o.matrixWorldNeedsUpdate = false; const k = o.children; for (let i = 0; i < k.length; i++) walk(k[i]) }
    walk(S); S.matrixWorldAutoUpdate = false; try { this.cp.render(dt) } finally { S.matrixWorldAutoUpdate = true }
  }
  /** 換畫面前先留一張現在的樣子，再慢慢淡掉，東西就不會突然消失 */
  ghost(ms = 520) {
    if (this.still) return; const c = this.gh ??= (() => { const e = document.createElement('canvas'); e.id = 'ghost'; this.r.domElement.after(e); return e })(), g = this.r.domElement; this.render(0); c.width = g.width; c.height = g.height; c.getContext('2d').drawImage(g, 0, 0); c.getAnimations().forEach(a => a.cancel()); c.style.display = 'block'; const a = c.animate([{ opacity: 1 }, { opacity: 0 }], { duration: ms, easing: 'ease-in-out' }); a.onfinish = () => { c.style.display = 'none'; c.width = 1 }
  }
  /** 取代 n8ao 內建的透明物件處理：只走看得到的物件，沒有的那一類就不畫 */
  clearParts(r) {
    const ao = this.ao, S = this.scene, bg = S.background, col = r.getClearColor(new THREE.Color()), al = r.getClearAlpha(), ad = r.autoClearDepth, L = [], kind = []; S.traverseVisible(o => { if (o.material) { const m = o.material; L.push(o); kind.push(o.userData.cannotReceiveAO ? 1 : !m.transparent || o.userData.treatAsOpaque ? 0 : m.depthWrite ? 2 : 1) } })
    S.background = null; r.autoClearDepth = false; r.setClearColor(0, 0); const u = ao.depthCopyPass.material.uniforms; u.depthTexture.value = ao.depthTexture; u.reverseDepthBuffer.value = false
    for (const [k, rt] of [[1, ao.transparencyRenderTargetDWFalse], [2, ao.transparencyRenderTargetDWTrue]]) { r.setRenderTarget(rt); r.clear(true, true, true); ao.depthCopyPass.render(r); if (kind.includes(k)) { for (let i = 0; i < L.length; i++) L[i].visible = kind[i] === k; r.render(S, this.cam) } }
    for (const o of L) o.visible = true; r.setClearColor(col, al); S.background = bg; r.autoClearDepth = ad
  }
  /** 預先編譯：要在合成器的畫布上編，參數才會跟實際繪製時一樣 */
  compile() { const r = this.r, old = r.getRenderTarget(); r.setRenderTarget(this.cp.inputBuffer); r.compile(this.scene, this.cam); r.setRenderTarget(old); const t = performance.now()
    return new Promise(ok => { const f = () => r.info.programs.every(p => p.isReady()) || performance.now() - t > 8000 ? ok() : setTimeout(f, 12); setTimeout(f, 8) }) }      // 同一材質會有好幾個版本，要等全部編好
  /** 依實際速度調整畫質：慢了就降一級，穩定順暢一陣子再升回來 */
  adapt(raw) {
    if (document.hidden || raw > 120 || raw < 1) return; const a = this.ad ??= { ms: 12, t: 0, ok: 0, cap: 0, was: 0, stop: 0 }; if (this.busy?.()) { a.t = 0; a.ms = 12; return }      // 背景還在載東西時不算
    a.t += raw; a.stop -= raw; a.ms += (raw - a.ms) * Math.min(1, raw / 450); if (a.t < 1100) return
    if (a.ms > 21.5 && this.lv < 4 && a.stop <= 0) {
      if (a.was && a.ms > a.was * .93) { this.level(Math.max(0, this.lv - 1)); a.stop = 3e4; a.was = 0 }      // 降了也沒變快（例如螢幕本來就只有 30 格），就不要犧牲畫質
      else { if (a.back) a.cap = this.lv + 1; a.was = a.ms; this.level(this.lv + 1) } a.t = a.ok = 0; a.ms = 15; a.back = false
    } else if (a.ms < 17.6) { a.was = 0; a.ok += raw; if (this.lv > a.cap && a.ok > (a.ms < 10 ? 1500 : 6000)) { this.level(this.lv - 1); a.t = a.ok = 0; a.back = true } } else { a.ok = 0; if (a.was && a.ms < 21.5) a.was = 0 }
  }
  level(l) { this.lv = l; const m = this.max, ms = l < 3 ? 4 : 0; if (this.cp.multisampling !== ms) this.cp.multisampling = ms; this.setQuality(Math.max(.7, Math.min(m, [m, Math.max(1, m * .8), 1, 1, .75][l])), l < 2) }
  /** 頂點資料分批送進顯示卡 */
  async upload(list, next) {
    const S = this.upS ??= new THREE.Scene(), r = this.r; let t = performance.now(); for (const p of list) {
      if (p.geometry._up && (!p.isInstancedMesh || p._up)) continue; p.geometry._up = p._up = true; const v = p.visible, f = p.frustumCulled, old = r.getRenderTarget(); p.visible = true; p.frustumCulled = false; S.children = [p]; r.setRenderTarget(this.pickRT); r.render(S, this.cam); r.setRenderTarget(old); p.visible = v; p.frustumCulled = f; S.children = []
      if (performance.now() - t > 5) { await next(); t = performance.now() }
    }
  }
  setQuality(dpr, ao) { this.q = { dpr, ao }; this.r.setPixelRatio(dpr); this.ao.enabled = ao; this.resize() }
}
class Grade extends Effect { constructor() { super('Grade', `void mainImage(const in vec4 c,const in vec2 uv,out vec4 o){ vec3 k=pow(clamp(c.rgb,0.,1.),vec3(1./2.2)); float l=dot(k,vec3(.2126,.7152,.0722)); k=mix(vec3(l),k,1.2); k=mix(k,k*k*(3.-2.*k),.32); o=vec4(pow(clamp(k,0.,1.),vec3(2.2)),c.a); }`) } }
