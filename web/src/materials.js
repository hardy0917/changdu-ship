import * as THREE from 'three'

/** 等下一格；分頁在背景時 rAF 會停，所以加個備援 */
export const tickNext = () => new Promise(r => { let d = false; const f = () => { if (!d) { d = true; r() } }; requestAnimationFrame(f); setTimeout(f, 120) })
const TAG = { facade: /^facade/, tint: /^(leaf|facade|crop|roof|paint|glass_dark)/ }
const NOISE = `
float h31(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float n3(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
 return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z); }`

/** 與 Blender 共用 materials.json 的材質庫；貼圖只載一次 */
export class Materials {
  constructor(defs, base, aniso) { this.defs = defs; this.base = base; this.aniso = aniso; this.cache = {}; this.tex = {}; this.half = innerWidth <= 820; this.time = { value: 0 } }
  add(defs) { Object.assign(this.defs, defs) }
  texture(name, kind) {
    const k = `${name}_${kind}`
    return this.tex[k] ??= (() => {
      const t = new THREE.Texture(); t.up = this.fetch(t, `${this.base}tex/${k}.jpg`); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = false; t.anisotropy = this.aniso
      if (kind === 'c' || kind === 'e') t.colorSpace = THREE.SRGBColorSpace
      return t
    })()
  }
  /** 圖片在背景解碼，再一張一張送進顯示卡，畫面才不會停住；手機用一半大小 */
  async fetch(t, url) {
    try {
      const b = await (await fetch(url)).blob(), o = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }; let i = await createImageBitmap(b, o); if (this.half && i.width > 1024) { const w = i.width, h = i.height; i.close(); i = await createImageBitmap(b, { ...o, resizeWidth: w >> 1, resizeHeight: h >> 1, resizeQuality: 'high' }) }
      t.image = i; await new Promise(r => { (this.queue ??= []).push([t, r]); this.pump() })
    } catch (e) { console.warn('貼圖載入失敗', url, e) }
  }
  async pump() {
    if (this.pumping || !this.r) return; this.pumping = true
    while (this.queue?.length) { if (!this.rush && this.hold?.()) { await tickNext(); continue } const a = performance.now(); let px = 0; do { const [t, ok] = this.queue.shift(); px += t.image.width * t.image.height; t.needsUpdate = true; this.r.initTexture(t); t.image.close?.(); ok() } while (this.queue.length && performance.now() - a < 3 && px < 3e6); await tickNext() } this.pumping = false
  }
  /** 這些材質用到的貼圖都進顯示卡了 */
  settle(list, bg) { const P = []; for (const m of list) for (const k of ['map', 'normalMap', 'roughnessMap', 'emissiveMap']) if (m[k]?.up) P.push(m[k].up); this.rush = (this.rush ?? 0) + (bg ? 0 : 1); return Promise.all(P).finally(() => { if (!bg) this.rush-- }) }
  get(name) {
    if (this.cache[name]) return this.cache[name]
    const d = this.defs[name]; if (!d) { console.warn('缺材質', name); return this.cache[name] = new THREE.MeshStandardMaterial({ color: '#888' }) }
    let m; const side = THREE.DoubleSide
    if (/^plasma/.test(name)) m = this.plasma(d, name)
    else if (name === 'field') m = this.plasma(d, name)
    else if (d.emissive && d.color === '#000000') { m = new THREE.MeshBasicMaterial({ side }); m.color.set(d.emissive).multiplyScalar(d.estr * .42) }
    else {
      m = new THREE.MeshStandardMaterial({ side, roughness: Math.min(1, d.rough), metalness: d.metal }); m.color.set(d.color); if (d.boost) m.color.multiplyScalar(d.boost)
      if (d.tex) {
        const custom = /^[MDKEYNFRZ]\d\d/.test(d.tex), has = k => !custom || (d.maps ?? 'c').includes(k)
        m.map = this.texture(d.tex, 'c')
        if (has('n')) { m.normalMap = this.texture(d.tex, 'n'); m.normalScale.set(.8, .8) }
        if (has('r')) { m.roughnessMap = this.texture(d.tex, 'r'); m.roughness = d.rough }
      }
      if (d.emissive) { m.emissive.set(d.emissive); m.emissiveIntensity = d.estr * .55; if (d.tex && (/^(facade|shipwin|radiator|screen|data)/.test(d.tex) || (d.maps ?? '').includes('e'))) m.emissiveMap = this.texture(d.tex, 'e') }
      if ((d.opacity ?? 1) < 1) { m.transparent = true; m.opacity = d.opacity; m.depthWrite = false; m.envMapIntensity = 1.6 }
      this.tweak(m, name, d)
    }
    m.name = name; m.userData.glow = !!(m.isMeshBasicMaterial || m.isShaderMaterial); m.userData.clear = m.transparent
    return this.cache[name] = m
  }
  /** 每個實例微調色調、錯開窗戶圖案；大面積加低頻色差避免重複感 */
  tweak(m, name, d) {
    const fac = TAG.facade.test(name), tint = TAG.tint.test(name), macro = !fac && !/^[MDKEYNFRZ]\d\d/.test(name) && !m.transparent
    if (!fac && !tint && !macro) return
    m.onBeforeCompile = s => {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vTint; varying vec3 vLoc;')
        .replace('#include <uv_vertex>', `#include <uv_vertex>
        vTint=.5; vLoc=position;
        #ifdef USE_INSTANCING
          vec3 ip=instanceMatrix[3].xyz; vTint=fract(sin(dot(ip,vec3(12.9898,78.233,37.719)))*43758.5453); vLoc+=ip;
          ${fac ? 'vec2 so=floor(fract(vec2(vTint*7.13,vTint*13.7))*25.)/25.; vMapUv+=so;\n#ifdef USE_EMISSIVEMAP\nvEmissiveMapUv+=so;\n#endif\n#ifdef USE_NORMALMAP\nvNormalMapUv+=so;\n#endif\n#ifdef USE_ROUGHNESSMAP\nvRoughnessMapUv+=so;\n#endif' : ''}
        #endif`)
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vTint; varying vec3 vLoc;' + NOISE)
        .replace('#include <map_fragment>', `#include <map_fragment>
        ${tint ? 'diffuseColor.rgb*=mix(vec3(.74,.78,.82),vec3(1.16,1.1,1.02),vTint);' : ''}
        ${macro ? `float mv=n3(vLoc*${(1.3 / Math.max(.5, Array.isArray(d.tile) ? 4 : d.tile)).toFixed(3)}); diffuseColor.rgb*=.86+.26*mv;` : ''}`)
    }
    m.customProgramCacheKey = () => `t${+fac}${+tint}${macro ? (Array.isArray(d.tile) ? 4 : d.tile) : 0}`
  }
  plasma(d, name) {
    const c = new THREE.Color(d.emissive), field = name === 'field'
    return new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
      uniforms: { c: { value: c }, k: { value: field ? .22 : d.estr * .16 }, t: this.time, f: { value: field ? 1 : 0 } },
      vertexShader: `varying vec3 vN,vV,vP; void main(){ vec4 p=vec4(position,1.);vec3 n=normal;
        #ifdef USE_INSTANCING
        p=instanceMatrix*p; n=mat3(instanceMatrix)*n;
        #endif
        vP=p.xyz; vec4 m=modelViewMatrix*p; vV=-m.xyz; vN=normalMatrix*n; gl_Position=projectionMatrix*m; }`,
      fragmentShader: `uniform vec3 c; uniform float k,t,f; varying vec3 vN,vV,vP; ${NOISE}
        void main(){ float nv=abs(dot(normalize(vN),normalize(vV))); float w=n3(vP*2.2+vec3(t*1.4,0.,0.))*.6+n3(vP*6.+vec3(t*3.,t,0.))*.4;
        float a=mix(pow(nv,1.4)*(.35+1.1*w), pow(1.-nv,2.)*(.5+.6*w), f); gl_FragColor=vec4(c*k*a*2.2, 1.); }`
    })
  }
}
