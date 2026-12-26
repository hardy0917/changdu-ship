// 「拿起來玩」：把一個零件單獨拿出來，拆成小塊、晃裡面的液體、把土倒過來。
import * as THREE from 'three'
import { split, dispose } from './pieces.js'
import { Fluid, vessel, pebbles } from './fluid.js'
import { PLAY, LIQ, shape } from './play-data.js'

const GR = [['地球', 1], ['月球', .165], ['無重力', 0]], esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`), ease = x => x * x * (3 - 2 * x), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), phone = () => innerWidth <= 820
const Q = () => new THREE.Quaternion(), V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z)
export const playable = k => PLAY[k]
/** 零件頁上的入口按鈕 */
export const playCard = (code, part) => { const p = PLAY[`${code}.${part}`]; return (p ? `<button class="how2" data-play="${code}.${part}.flow"><b>${p.kind === 'liquid' ? `晃一晃${esc(p.name)}` : `把${esc(p.name)}倒過來`}</b><span>${p.kind === 'liquid' ? '裝進玻璃容器，拖著它轉，看液體怎麼流' : '裝進沙漏，看它一粒一粒往下掉'}</span></button>` : '') + `<button class="how2 lay" data-play="${code}.${part}.take"><b>拿起來拆</b><span>分成一塊一塊，可以拖、可以轉、可以裝回去</span></button>` }
export const playList = (codes, name) => { const L = Object.keys(PLAY).filter(k => codes.includes(k.split('.')[0])); return L.length ? `<h3>可以晃、可以倒的 <small>${L.length} 樣</small></h3><div class="plg">${L.map(k => `<button data-play="${k}.flow"><b>${esc(PLAY[k].name)}</b><span>${esc(name(k.split('.')[0]))}</span></button>`).join('')}</div>` : '' }

export class Bench {
  constructor({ stage, mats, reduce, info, onUI, onClose }) {
    Object.assign(this, { stage, mats, reduce, info, onUI, onClose }); this.on = false; this.root = new THREE.Group(); this.root.visible = false; stage.scene.add(this.root); this.hold = new THREE.Group(); this.hold.matrixAutoUpdate = false; this.root.add(this.hold); this.q = Q(); this.w = V(); this.pos = V(); this.pv = V(); this.grav = 0; this.dist = 6; this.zoom = 1; this.tk = 0; this.ray = new THREE.Raycaster(); this.n = phone() ? 2400 : 5000; this.hand = 'part'
    const e = this.el = document.createElement('div'); e.id = 'bench'; e.innerHTML = `<div class="bb"><label class="bx" data-k="take"><span>拆開</span><input type="range" min="0" max="1" step="0.001" value="0" aria-label="拆開程度"><output>0%</output></label><button data-b="home" data-k="take">裝回去</button><span class="seg" data-k="take" role="group" aria-label="拖動時"><button data-b="part">拿零件</button><button data-b="turn">轉整個</button></span><button data-b="flip" data-k="flow">倒過來</button><button data-b="shake" data-k="flow">搖一搖</button><span class="seg" data-k="flow" role="group" aria-label="重力">${GR.map((g, i) => `<button data-b="g${i}">${g[0]}</button>`).join('')}</span><button data-b="baf" data-k="flow">隔板</button><button data-b="mode"></button><button data-b="close">結束</button></div>`; document.body.appendChild(e); this.sl = e.querySelector('input'); this.out = e.querySelector('output')
    e.addEventListener('click', ev => { const b = ev.target.closest('[data-b]')?.dataset.b; if (b) this.act(b) }); this.sl.addEventListener('input', () => { this.e = +this.sl.value; for (const p of this.sp?.pcs ?? []) { p.free = false; p.pop = false } this.bar() }); this.bind()
  }
  act(b) {
    if (b === 'close') return this.close(); if (b === 'mode') return this.open(this.model, this.part, this.mode === 'take' ? 'flow' : 'take')
    if (b === 'home') { this.e = 0; for (const p of this.sp?.pcs ?? []) p.free = p.pop = false } else if (b === 'part' || b === 'turn') this.hand = b
    else if (b === 'flip') this.flip(); else if (b === 'shake') this.shk = 1.1; else if (b[0] === 'g') { this.grav = +b[1]; if (this.grav === 2) this.pv.set(.8, .5, 0) } else if (b === 'baf') { this.baf = !this.baf; const s = this.shape, o = this.baf ? s.baf : []; this.vessel.setBaf(o); this.post({ walls: { prof: s.prof, obs: o } }) } this.bar()
  }
  flip() { this.turn = { a: this.q.clone(), k: 0, ax: V(0, 0, 1).applyQuaternion(this.stage.cam.quaternion) }; this.w.set(0, 0, 0) }
  bar() {
    const e = this.el, p = PLAY[this.key], t = this.mode; for (const q of e.querySelectorAll('[data-k]')) q.hidden = q.dataset.k !== t || (q.dataset.b === 'baf' && !p?.baf); const P = (b, v) => e.querySelector(`[data-b=${b}]`).setAttribute('aria-pressed', v); P('part', this.hand === 'part'); P('turn', this.hand === 'turn'); P('baf', !!this.baf); GR.forEach((_, i) => P('g' + i, i === this.grav)); const m = e.querySelector('[data-b=mode]'); m.hidden = !p; m.textContent = t === 'take' ? (p?.kind === 'liquid' ? '晃液體' : '倒土') : '拆零件'
    if (p?.kind === 'grain' && t === 'take') m.textContent = '倒倒看'; this.sl.value = this.e; this.sl.style.setProperty('--v', `${this.e * 100}%`); this.out.textContent = `${Math.round(this.e * 100)}%`
  }
  panel() {
    const [c, k] = this.key.split('.'), I = this.info(c, k), p = PLAY[this.key], n = this.sp?.pcs.length, tip = L => `<ul class="how">${L.map(([a, b]) => `<li><b>${a}</b><span>${b}</span></li>`).join('')}</ul>`, touch = phone()
    if (this.mode === 'flow') return `<button class="back" data-play="">‹ ${esc(I.name)}</button><h2>${esc(p.name)}</h2><p class="tag">取自「${esc(I.name)}」，裝在縮小的玻璃容器裡</p><p>${esc(p.text)}</p>${tip([['拖動', '抓住哪一頭，就轉哪一頭'], ['甩一下', '拖快一點再放開，' + (p.kind === 'liquid' ? '液體會衝過頭' : '顆粒會被甩散')], ['倒過來', '翻半圈，也可以自己慢慢轉'], ['重力', '月球是地球的六分之一；無重力會飄起來']])}<button class="how2 lay" data-play="${this.key}.take"><b>拆「${esc(I.name)}」</b><span>分成一塊一塊，可以拿起來看</span></button>${this.others()}<p class="note">流動是即時算出來的，大約 ${this.count ? Math.round(this.count / 100) * 100 : '幾千'} ${p.kind === 'liquid' ? '個小水滴' : '顆'}。顏色和快慢為了看清楚有調整過。</p>`
    return `<button class="back" data-play="">‹ ${esc(I.name)}</button><h2>${esc(I.name)}</h2><p class="tag">${n ? `拆成 ${n} 塊` : '正在拆成小塊'}</p>${tip([[touch ? '拖零件' : '拖零件', '把那一塊拿起來，放手會飄在旁邊'], ['點一下', '彈出來，再點一下裝回去'], ['拖空白處', '轉整個零件'], [touch ? '兩指' : '滾輪', '放大、縮小']])}${p ? `<button class="how2" data-play="${this.key}.flow"><b>${p.kind === 'liquid' ? `晃一晃${esc(p.name)}` : `把${esc(p.name)}倒過來`}</b><span>${p.kind === 'liquid' ? '拖著容器轉，看液體怎麼流' : '裝進沙漏，看它往下掉'}</span></button>` : ''}<h3>這是什麼</h3><p>${esc(I.desc)}</p>${I.next ? `<div class="nav"><button data-play="${c}.${I.prev[0]}.take">上一個<br><b>${esc(I.prev[1])}</b></button><button data-play="${c}.${I.next[0]}.take">下一個<br><b>${esc(I.next[1])}</b></button></div>` : ''}<p class="note">小塊是照模型相連的面自動分的，太碎的零件會黏在旁邊的大塊上。</p>`
  }
  others() { const K = Object.keys(PLAY).filter(k => this.codes.includes(k.split('.')[0])), i = K.indexOf(this.key), a = K[(i - 1 + K.length) % K.length], b = K[(i + 1) % K.length]; return K.length > 1 ? `<div class="nav"><button data-play="${a}.flow">上一樣<br><b>${esc(PLAY[a].name)}</b></button><button data-play="${b}.flow">下一樣<br><b>${esc(PLAY[b].name)}</b></button></div>` : '' }

  // ---------------------------------------------------------- 開關
  async open(model, part, mode = 'take') {
    const tk = ++this.tk, first = !this.on, S = this.stage; this.clear(); this.model = model; this.part = part; this.key = `${model.code}.${part}`; if (!PLAY[this.key]) mode = 'take'; this.mode = mode; this.e = 0; this.zoom = 1; this.turn = null; this.shk = 0; this.w.set(0, 0, 0); this.pos.set(0, 0, 0); this.pv.set(0, 0, 0); this.q.identity(); this.baf = !!PLAY[this.key]?.baf; this.grav = 0
    if (first) { this.back = { p: S.cam.position.clone(), t: S.ctl.target.clone(), env: S.scene.environmentIntensity, key: S.key.intensity, vis: [] }; this.on = true; S.ctl.enabled = false; document.body.classList.add('bn') }
    for (const o of S.scene.children) if (o !== this.root && o !== S.skyM && !o.isLight && o.visible && !(o.isObject3D && o === S.key.target)) { this.back.vis.push(o); o.visible = false }
    this.root.visible = true; S.setLights(null, V()); S.scene.environmentIntensity = 1.1; S.key.intensity = 3.2; S.frameLight(V(), 2.6); S.focus.uniforms.get('dim').value = 0; S.focus.uniforms.get('odim').value = 0; S.drawOver(false); S.ctl.target.set(0, 0, 0); this.cam(1, true); this.bar(); this.onUI()
    if (mode === 'flow') this.pour(); else {
      const v = model.meta.views?.[0], P = model.parts.get(part); if (v) { const a = (-v.az - 90) * Math.PI / 180; this.q.setFromAxisAngle(V(0, 1, 0), a + Math.PI * 0) } const s = await split(P, phone() ? 26 : 46, () => tk === this.tk && this.on); if (tk !== this.tk || !s) return
      this.sp = s; this.hold.add(s.root); for (const p of s.pcs) Object.assign(p, { p: p.c.clone(), v: V(), q: Q(), w: V(), free: false, pop: false }); this.k = 1 / s.R; await S.compile().catch(() => { }); if (tk !== this.tk) return; this.onUI(); this.bar(); this.e = .001; if (!this.reduce) this.show = 1.2
    }
  }
  clear() { if (this.sp) { this.hold.remove(this.sp.root); dispose(this.sp); this.sp = null } if (this.vessel) { this.hold.remove(this.vessel); this.vessel.traverse(o => { o.geometry?.dispose(); o.material?.dispose() }); this.vessel = null } if (this.peb) { this.root.remove(this.peb); this.peb.geometry.dispose(); this.peb.material.dispose(); this.peb.dispose(); this.peb = null } if (this.fluid) this.fluid.quad.visible = false; this.grab = null; this.job = (this.job ?? 0) + 1; this.busy = false; this.count = 0; this.show = 0; this.hl = null }
  close(quiet) { if (!this.on) return; this.tk++; this.clear(); const S = this.stage, b = this.back; this.on = false; this.root.visible = false; for (const o of b.vis) o.visible = true; S.ctl.enabled = true; S.cam.position.copy(b.p); S.ctl.target.copy(b.t); S.scene.environmentIntensity = b.env; S.key.intensity = b.key; S.shadowDirty = 2; document.body.classList.remove('bn'); this.worker?.terminate(); this.worker = null; this.onClose(quiet) }
  /** 鏡頭固定，轉的是零件 */
  cam(k, now) { const S = this.stage, s = S.shift, H = Math.tan(S.cam.fov * Math.PI / 360), fw = (S.w - s.x - s.z) / S.w * S.w / S.h, fh = (S.h - s.y - s.w) / S.h, d = (this.mode === 'flow' ? (this.shape?.bound ?? 1.3) * 1.27 : 1.28 + this.e * 1.05) / (H * Math.min(fw, fh)) / this.zoom; this.dist = now ? d : this.dist + (d - this.dist) * k; const el = .2; S.cam.position.set(0, Math.sin(el) * this.dist, Math.cos(el) * this.dist); S.cam.lookAt(0, 0, 0); S.cam.updateMatrixWorld() }

  // ---------------------------------------------------------- 液體與顆粒
  pour() {
    const p = PLAY[this.key], s = this.shape = shape(p.shape, p.big), o = this.baf ? s.baf : []; this.vessel = vessel(s.prof, o, s.rings); this.hold.add(this.vessel); this.k = 1; this.q.set(...s.q); this.worker ??= this.spawn(); const liquid = p.kind === 'liquid', L = LIQ[p.liq]
    if (liquid) { this.fluid ??= new Fluid(this.stage); if (!this.fluid.quad.parent) this.root.add(this.fluid.quad) } this.acc = 0; this.busy = true; this.slow = 0; const id = ++this.job; this.post({ init: { id, kind: p.kind, prof: s.prof, obs: o, bound: s.bound, neck: s.neck, q: this.q.toArray(), fill: p.fill, n: Math.round(this.n * (liquid ? 1 : .8)), vary: p.vary, top: !liquid, visc: L?.visc, tension: L?.tension, stick: L?.metal || L?.visc === 0 ? 0 : .03 } }); this.fresh = true
  }
  spawn() { const w = new Worker(new URL('./sim.worker.js', import.meta.url), { type: 'module' }); w.onmessage = e => this.got(e.data); w.onerror = e => { console.error(e); this.busy = true }; return w }
  post(m, t) { this.worker?.postMessage(m, t ?? []) }
  got(m) {
    if (!this.on || this.mode !== 'flow') return; const p = PLAY[this.key]
    if (m.ready) { if (!this.fresh) return; this.fresh = false; this.count = m.n; if (p.kind === 'liquid') this.fluid.setup(m.n, m.d, LIQ[p.liq]); else { if (this.peb) { this.root.remove(this.peb); this.peb.dispose() } this.peb = pebbles(m.n, p.col); this.root.add(this.peb) } this.busy = false; this.steps = 0; this.onUI(); return }
    if (this.fresh || m.id !== this.job) return; const a = new Float32Array(m.buf); if (p.kind === 'liquid') this.fluid.update(a); else if (this.peb) { this.peb.instanceMatrix.array.set(a); this.peb.instanceMatrix.needsUpdate = true; this.peb.visible = true } this.spare = m.buf; this.shown = { q: m.q, pos: m.pos }; this.busy = false
    if (++this.steps === 45 && m.ms > 13 && this.n > 1500) { this.n = Math.round(this.n * clamp(10 / m.ms, .45, .85)); const q = this.q.clone(); const id = ++this.job, s = this.shape, L = LIQ[p.liq]; this.fresh = true; this.busy = true; this.spare = null; this.post({ init: { id, kind: p.kind, prof: s.prof, obs: this.baf ? s.baf : [], bound: s.bound, neck: s.neck, q: q.toArray(), fill: p.fill, n: Math.round(this.n * (p.kind === 'liquid' ? 1 : .8)), vary: p.vary, top: p.kind !== 'liquid', visc: L?.visc, tension: L?.tension, stick: .03 } }) }
  }

  // ---------------------------------------------------------- 每格
  frame(dt) {
    const S = this.stage; this.mats.time.value += dt; this.cam(1 - Math.exp(-dt * 6)); if (this.turn) { const t = this.turn; t.k = Math.min(1, t.k + dt / (this.reduce ? .01 : 1.1)); this.q.copy(Q().setFromAxisAngle(t.ax, Math.PI * ease(t.k))).multiply(t.a); if (t.k >= 1) this.turn = null }
    else if (!this.grab || this.grab.piece) { const l = this.w.length(); if (l > 1e-4) { this.q.premultiply(Q().setFromAxisAngle(this.w.clone().divideScalar(l), l * dt)); this.w.multiplyScalar(Math.exp(-dt * 2.6)) } } this.q.normalize()
    const f = V().copy(this.pos).multiplyScalar(this.grab && !this.grab.piece ? -30 : -70); this.pv.addScaledVector(f, dt).multiplyScalar(Math.exp(-dt * 7)); this.pos.addScaledVector(this.pv, dt); if (this.pos.length() > .5) this.pos.setLength(.5)
    const pos = this.pos.clone(), q = this.q.clone(); if (this.shk > 0) { this.shk -= dt; const a = Math.min(1, this.shk * 2) * Math.min(1, (1.1 - this.shk) * 6), t = this.shk * 26; pos.x += Math.sin(t) * .17 * a; pos.y += Math.sin(t * 1.37 + 1) * .08 * a; q.premultiply(Q().setFromAxisAngle(V(0, 0, 1), Math.sin(t * .8) * .16 * a)) }
    if (this.mode === 'flow') {
      this.acc += dt; if (!this.busy && this.count && this.acc > .006) { const g = 9 * GR[this.grav][1]; this.busy = true; const m = { q: q.toArray(), pos: pos.toArray(), g: [0, -g, 0], dt: Math.min(.05, this.acc), id: this.job, buf: this.spare }; this.acc = 0; const b = this.spare; this.spare = null; this.post(m, b ? [b] : []) }
      if (this.shown && this.steps) { q.fromArray(this.shown.q); pos.fromArray(this.shown.pos) } this.hold.matrix.compose(pos, q, V(1, 1, 1)); this.hold.matrixWorldNeedsUpdate = true; S.shadowDirty = 1; if (this.fluid) this.fluid.prepass(this.mats.time.value)
    } else if (this.sp) this.pieces(dt, pos, q)
    S.skyU.paper.value = document.body.classList.contains('light') ? 1 : 0; const h = this.hl; if (h || this._m) S.drawMask(h?.meshes ?? [], []); this._m = !!h
  }
  pieces(dt, pos, q) {
    const s = this.sp, W = this.hold.matrix, U = V(), n = s.pcs.length; W.compose(pos, q, V(this.k, this.k, this.k)).multiply(new THREE.Matrix4().makeTranslation(-s.C.x, -s.C.y, -s.C.z)); this.hold.matrixWorldNeedsUpdate = true; if (this.show > 0) { this.show -= dt; const t = 1.2 - this.show; if (!this.grab) { this.e = t > 1.2 ? .55 : .55 * ease(clamp(t / 1.2, 0, 1)); this.bar() } } let move = this.grab || this.w.lengthSq() > 1e-5
    for (const p of s.pcs) {
      const g = this.grab?.piece === p; let goal = null; if (g) goal = this.grab.goal; else if (!p.free) { const k = ease(clamp((this.e * 1.35 - p.rank * .35) / 1, 0, 1)), o = p.pop ? Math.max(k, .8) : k; goal = U.copy(p.c).lerp(p.t, o); if (o > .02 && !this.reduce) goal.y += Math.sin(this.mats.time.value * .8 + p.rank * 20) * s.R * .008 * o; p.o = o }
      if (goal) { const w = g ? 17 : 8.5, d = Math.exp(-w * dt), ox = p.p.clone().sub(goal), tm = p.v.clone().addScaledVector(ox, w).multiplyScalar(dt); p.v.addScaledVector(tm, -w).multiplyScalar(d); p.p.copy(goal).add(ox.add(tm).multiplyScalar(d)) }
      else { p.p.addScaledVector(p.v, dt); p.v.multiplyScalar(Math.exp(-dt * .9)); const r = p.p.distanceTo(s.C); if (r > s.R * 2.2) p.v.addScaledVector(U.copy(s.C).sub(p.p), dt * 1.5) }
      if (g || p.free) { const l = p.w.length(); if (l > 1e-3) p.q.premultiply(Q().setFromAxisAngle(p.w.clone().divideScalar(l), l * dt)); p.w.multiplyScalar(Math.exp(-dt * (g ? 3 : .5))) } else p.q.slerp(Q().setFromAxisAngle(p.ax, p.tw * (p.o ?? 0)), 1 - Math.exp(-dt * 6))
      if (p.v.lengthSq() > s.R * s.R * 1e-6) move = true; p.g.position.copy(p.p); p.g.quaternion.copy(p.q)
    } if (move) S_dirty(this.stage)
  }

  // ---------------------------------------------------------- 手勢
  bind() {
    const c = this.stage.r.domElement, P = new Map(); let pinch = 0
    const ndc = e => { const S = this.stage; return new THREE.Vector2(e.clientX / S.w * 2 - 1, 1 - e.clientY / S.h * 2) }
    c.addEventListener('pointerdown', e => {
      if (!this.on) return; P.set(e.pointerId, [e.clientX, e.clientY]); c.setPointerCapture?.(e.pointerId); if (P.size === 2) { const [a, b] = [...P.values()]; pinch = Math.hypot(a[0] - b[0], a[1] - b[1]); this.grab = null; this.hl = null; return }
      const S = this.stage; this.w.set(0, 0, 0); this.show = 0; this.turn = null; this.grab = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: performance.now() }
      if (this.mode === 'take' && this.sp && e.button === 0) { this.ray.setFromCamera(ndc(e), S.cam); this.hold.updateMatrixWorld(true); const h = this.ray.intersectObjects(this.sp.root.children, true).find(h => h.object.userData.p); if (h) { const p = h.object.userData.p; this.grab.hit = p; this.hl = p; if (this.hand === 'part') { const n = V(0, 0, 1).applyQuaternion(S.cam.quaternion); this.grab.plane = new THREE.Plane().setFromNormalAndCoplanarPoint(n, h.point); this.grab.off = this.hold.worldToLocal(h.point.clone()).sub(p.p); this.grab.cand = p } } }
    })
    c.addEventListener('pointermove', e => {
      if (!this.on || !P.has(e.pointerId)) return; P.set(e.pointerId, [e.clientX, e.clientY]); if (P.size === 2) { const [a, b] = [...P.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) this.zoom = clamp(this.zoom * d / pinch, .5, 5); pinch = d; return }
      const g = this.grab, S = this.stage; if (!g) return; const dx = e.clientX - g.x, dy = e.clientY - g.y, now = performance.now(), dt = Math.max(.008, (now - g.t) / 1000); if (!g.moved && Math.hypot(e.clientX - g.x0, e.clientY - g.y0) < 5) return; g.moved = true; g.x = e.clientX; g.y = e.clientY; g.t = now
      if (g.cand) { this.ray.setFromCamera(ndc(e), S.cam); const w = this.ray.ray.intersectPlane(g.plane, V()); if (w) { g.piece = g.cand; g.goal = this.hold.worldToLocal(w).sub(g.off); const r = Q().copy(this.q).invert(); g.cand.w.addScaledVector(V(dy, dx, 0).applyQuaternion(r), .012); if (g.cand.w.length() > 2.5) g.cand.w.setLength(2.5) } return }
      // 抓住邊緣就像方向盤一樣轉，抓中間就往前後翻
      const s = S.shift, cx = (S.w - s.z + s.x) / 2, cy = (S.h - s.w + s.y) / 2, R = Math.min(S.w - s.x - s.z, S.h - s.y - s.w) * .5, px = e.clientX - cx, py = e.clientY - cy, L = Math.hypot(px, py), k = Math.min(1, L / R) ** 1.2, tan = L > 4 ? (px * dy - py * dx) / (L * L) : 0, roll = -tan * Math.min(1, L / (R * .35)) * k, ux = -py / (L || 1), uy = px / (L || 1), tg = dx * ux + dy * uy, rx = dx - ux * tg * k, ry = dy - uy * tg * k, sp = 3.0 / R / 1.6
      const v = V(ry * sp, rx * sp, roll).applyQuaternion(S.cam.quaternion), l = v.length(); if (l > 1e-6) this.q.premultiply(Q().setFromAxisAngle(v.clone().divideScalar(l), l)); this.w.lerp(v.divideScalar(dt), .5); if (this.w.length() > 9) this.w.setLength(9); if (this.mode === 'flow') { this.pv.x += dx / R * 5; this.pv.y -= dy / R * 5 }
    })
    const up = e => { if (!P.delete(e.pointerId) || !this.on) return; pinch = 0; const g = this.grab; this.grab = null; this.hl = null; if (!g) return; if (g.piece) { const p = g.piece, near = p.p.distanceTo(p.c) < this.sp.R * .16; p.free = !near; p.pop = false; if (near) p.v.set(0, 0, 0) } else if (!g.moved && g.hit) { const p = g.hit; if (p.free) { p.free = false; p.pop = false } else p.pop = !p.pop } if (performance.now() - g.t > 90) this.w.set(0, 0, 0) }
    addEventListener('pointerup', up); addEventListener('pointercancel', up); c.addEventListener('wheel', e => { if (!this.on) return; e.preventDefault(); this.zoom = clamp(this.zoom * Math.exp(-e.deltaY * .0011), .5, 5) }, { passive: false })
    addEventListener('keydown', e => { if (!this.on) return; if (e.key === 'Escape') { e.stopImmediatePropagation(); this.close() } else if (e.key === ' ' && this.mode === 'flow' && !e.target.closest?.('button')) { e.preventDefault(); this.flip() } }, true)
  }
}
const S_dirty = s => { s.shadowDirty = 1 }
