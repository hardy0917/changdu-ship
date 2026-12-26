// 「拿起來玩」：把零件裡的液體、沙土、電漿單獨拿出來，用手晃、倒、甩。
import * as THREE from 'three'
import { Fluid, vessel, pebbles } from './fluid.js'
import { Orbit, Plasma, Sail } from './lab.js'
import { PLAY, LIQ, shape } from './play-data.js'

const GR = [['地球', 1], ['月球', .165], ['無重力', 0]], esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`), ease = x => x * x * (3 - 2 * x), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), phone = () => innerWidth <= 820
const Q = () => new THREE.Quaternion(), V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z)
export const playable = k => PLAY[k]
/** 零件頁上的入口按鈕 */
const VERB = {
  liquid: n => [`晃一晃${n}`, '裝進玻璃容器，拖著它轉，看液體怎麼流'], grain: (n, p) => p.shape === 'tub' ? [`把${n}倒來倒去`, '斜到一個程度，整片會一起滑下去'] : [`把${n}倒過來`, '看它一粒一粒往下掉'],
  orbit: n => [`玩玩看：${n}`, '丟一團東西進去，看它怎麼被拉長'], plasma: n => [`玩玩看：${n}`, '把磁場關掉，看電漿會怎樣'], sail: n => [`玩玩看：${n}`, '開燈照它，看光怎麼推著帆跑']
}
export const playCard = (code, part) => { const p = PLAY[`${code}.${part}`]; if (!p) return ''; const [a, b] = VERB[p.kind](esc(p.name), p); return `<button class="how2 lay" data-play="${code}.${part}.flow"><b>${a}</b><span>${b}</span></button>` }
export const playList = (codes, name) => { const L = Object.keys(PLAY).filter(k => codes.includes(k.split('.')[0])); return L.length ? `<h3>可以動手玩的 <small>${L.length} 樣</small></h3><div class="plg">${L.map(k => `<button data-play="${k}.flow"><b>${esc(PLAY[k].name)}</b><span>${esc(name(k.split('.')[0]))}</span></button>`).join('')}</div>` : '' }

const LAB = { orbit: Orbit, plasma: Plasma, sail: Sail }, TIP = {
  liquid: [['拖動', '抓住哪一頭，就轉哪一頭'], ['甩一下', '拖快一點再放開，液體會衝過頭'], ['倒過來', '翻半圈，也可以自己慢慢轉'], ['重力', '月球是地球的六分之一；無重力會飄起來']],
  grain: [['拖動', '抓住哪一頭，就轉哪一頭'], ['甩一下', '拖快一點再放開，顆粒會被甩散'], ['倒過來', '翻半圈，也可以自己慢慢轉'], ['重力', '月球是地球的六分之一；無重力會飄起來']],
  orbit: [['丟東西', '看它被拉長、繞圈，或是掉進去'], ['變重', '中間突然變重，軌道會怎麼變'], ['拖動', '換個角度看']], plasma: [['磁場', '關掉再打開，看粒子往哪裡跑'], ['加熱', '粒子跑得更快，繞的圈也更大'], ['拖動', '換個角度看']], sail: [['開燈', '關掉燈，帆就慢慢鬆下來'], ['拖動', '轉成側面，光就推不到'], ['搖一搖', '看波浪在帆上跑來跑去']]
}
export class Bench {
  constructor({ stage, mats, reduce, info, onUI, onClose }) {
    Object.assign(this, { stage, mats, reduce, info, onUI, onClose }); this.on = false; this.root = new THREE.Group(); this.root.visible = false; stage.scene.add(this.root); this.hold = new THREE.Group(); this.hold.matrixAutoUpdate = false; this.root.add(this.hold); this.q = Q(); this.w = V(); this.pos = V(); this.pv = V(); this.grav = 0; this.dist = 6; this.zoom = 1; this.tk = 0; this.n = phone() ? 2400 : 5000
    const e = this.el = document.createElement('div'); e.id = 'bench'; document.body.appendChild(e); e.addEventListener('click', ev => { const b = ev.target.closest('[data-b]')?.dataset.b; if (b) this.act(b) }); this.bind()
  }
  act(b) {
    if (b === 'close') return this.close(); if (this.lab) { if (this.lab.act(b) === 'shake') this.shk = 1.1; if (b === 'reset') { this.q.copy(this.q0); this.w.set(0, 0, 0) } return this.bar() }
    if (b === 'flip') this.flip(); else if (b === 'shake') this.shk = 1.1; else if (b[0] === 'g') { this.grav = +b[1]; if (this.grav === 2) this.pv.set(.8, .5, 0) } else if (b === 'baf') { this.baf = !this.baf; const s = this.shape, o = this.baf ? s.baf : []; this.vessel.setBaf(o); this.post({ walls: { prof: s.prof, obs: o } }) } this.bar()
  }
  flip() { if (this.lab) return; this.turn = { a: this.q.clone(), k: 0, ax: V(0, 0, 1).applyQuaternion(this.stage.cam.quaternion) }; this.w.set(0, 0, 0) }
  bar() {
    const p = PLAY[this.key], B = (b, t, on) => `<button data-b="${b}"${on == null ? '' : ` aria-pressed="${!!on}"`}>${t}</button>`, L = this.lab
    this.el.innerHTML = `<div class="bb">${L ? L.acts.map(([b, t, k], i) => k ? B(b, t, L[k]) : B(b, t).replace('<button', i ? '<button' : '<button class="hi"')).join('') : `<button class="hi" data-b="flip">倒過來</button>${B('shake', '搖一搖')}<span class="seg" role="group" aria-label="重力">${GR.map((g, i) => B('g' + i, g[0], i === this.grav)).join('')}</span>${p?.baf ? B('baf', '隔板', this.baf) : ''}`}${B('close', '結束')}</div>`
  }
  panel() {
    const [c, k] = this.key.split('.'), I = this.info(c, k), p = PLAY[this.key], fl = p.kind === 'liquid' || p.kind === 'grain'
    return `<button class="back" data-play="">‹ ${esc(I.name)}</button><h2>${esc(p.name)}</h2><p class="tag">取自「${esc(I.name).replace('「', '『').replace('」', '』')}」${fl ? '，裝在縮小的玻璃容器裡' : ''}</p><p>${esc(p.text)}</p><ul class="how">${TIP[p.kind].map(([a, b]) => `<li><b>${a}</b><span>${b}</span></li>`).join('')}</ul>${this.others()}<p class="note">${fl ? `流動是即時算出來的，大約 ${this.count ? Math.round(this.count / 100) * 100 : '幾千'} ${p.kind === 'liquid' ? '個小水滴' : '顆'}。顏色和快慢為了看清楚有調整過。` : '動作是照物理公式即時算出來的，大小和快慢為了看清楚有調整過。'}</p>`
  }
  others() { const K = Object.keys(PLAY).filter(k => this.codes.includes(k.split('.')[0])), i = K.indexOf(this.key), a = K[(i - 1 + K.length) % K.length], b = K[(i + 1) % K.length]; return K.length > 1 ? `<div class="nav"><button data-play="${a}.flow">上一樣<br><b>${esc(PLAY[a].name)}</b></button><button data-play="${b}.flow">下一樣<br><b>${esc(PLAY[b].name)}</b></button></div>` : '' }

  // ---------------------------------------------------------- 開關
  open(model, part) {
    const key = `${model.code}.${part}`, p = PLAY[key]; if (!p) return false; this.tk++; const S = this.stage; S.ghost(); this.clear(); Object.assign(this, { model, part, key, zoom: 1, turn: null, shk: 0, grav: 0, baf: !!p.baf }); this.w.set(0, 0, 0); this.pos.set(0, 0, 0); this.pv.set(0, 0, 0); this.q.identity()
    if (!this.on) { this.back = { p: S.cam.position.clone(), t: S.ctl.target.clone(), env: S.scene.environmentIntensity, key: S.key.intensity, vis: [] }; this.on = true; S.ctl.enabled = false; document.body.classList.add('bn') }
    for (const o of S.scene.children) if (o !== this.root && o !== S.skyM && !o.isLight && o.visible && !(o.isObject3D && o === S.key.target)) { this.back.vis.push(o); o.visible = false }
    this.root.visible = true; S.setLights(null, V()); S.scene.environmentIntensity = 1.1; S.key.intensity = 3.2; S.frameLight(V(), 2.6); S.focus.uniforms.get('dim').value = 0; S.focus.uniforms.get('odim').value = 0; S.drawMask([], []); S.drawOver(false); S.ctl.target.set(0, 0, 0)
    if (LAB[p.kind]) { document.body.classList.remove('light'); const L = this.lab = new LAB[p.kind]({ ...p, small: phone() }); this.shape = { bound: L.bound }; this.hold.add(L.obj); if (L.world) this.root.add(L.world); if (p.kind === 'orbit') this.q.setFromAxisAngle(V(1, 0, 0), .32); else if (p.kind === 'plasma') this.q.setFromAxisAngle(V(1, 0, 0), p.tube ? .1 : .55); else this.q.setFromAxisAngle(V(0, 1, 0), -.5) } else this.pour(); this.q0 = this.q.clone()
    this.cam(1, true); this.bar(); this.onUI(); return true
  }
  clear() { if (this.lab) { this.hold.remove(this.lab.obj); if (this.lab.world) this.root.remove(this.lab.world); this.lab.free(); this.lab = null } if (this.vessel) { this.hold.remove(this.vessel); this.vessel.traverse(o => { o.geometry?.dispose(); o.material?.dispose() }); this.vessel = null } if (this.peb) { this.root.remove(this.peb); this.peb.geometry.dispose(); this.peb.material.dispose(); this.peb.dispose(); this.peb = null } if (this.fluid) this.fluid.quad.visible = false; this.grab = null; this.job = (this.job ?? 0) + 1; this.busy = false; this.count = 0 }
  close(quiet) { if (!this.on) return; this.tk++; const S = this.stage, b = this.back; if (!quiet) S.ghost(); this.clear(); this.on = false; this.root.visible = false; for (const o of b.vis) o.visible = true; S.ctl.enabled = true; S.cam.position.copy(b.p); S.ctl.target.copy(b.t); S.scene.environmentIntensity = b.env; S.key.intensity = b.key; S.shadowDirty = 2; document.body.classList.remove('bn'); this.worker?.terminate(); this.worker = null; this.onClose(quiet) }
  /** 鏡頭固定，轉的是零件 */
  cam(k, now) { const S = this.stage, s = S.shift, H = Math.tan(S.cam.fov * Math.PI / 360), fw = (S.w - s.x - s.z) / S.w * S.w / S.h, fh = (S.h - s.y - s.w) / S.h, d = (this.shape?.bound ?? 1.3) * 1.27 / (H * Math.min(fw, fh)) / this.zoom; this.dist = now ? d : this.dist + (d - this.dist) * k; const el = .2; S.cam.position.set(0, Math.sin(el) * this.dist, Math.cos(el) * this.dist); S.cam.lookAt(0, 0, 0); S.cam.updateMatrixWorld() }

  // ---------------------------------------------------------- 液體與顆粒
  pour() {
    const p = PLAY[this.key], s = this.shape = shape(p.shape, p.big), o = this.baf ? s.baf : []; this.vessel = vessel(s.prof, o, s.rings); this.hold.add(this.vessel); this.q.set(...s.q); this.worker ??= this.spawn(); const liquid = p.kind === 'liquid', L = LIQ[p.liq]
    if (liquid) { this.fluid ??= new Fluid(this.stage); if (!this.fluid.quad.parent) this.root.add(this.fluid.quad) } this.acc = 0; this.busy = true; this.slow = 0; const id = ++this.job; this.post({ init: { id, kind: p.kind, prof: s.prof, obs: o, bound: s.bound, neck: s.neck, q: this.q.toArray(), fill: p.fill, n: Math.round(this.n * (liquid ? 1 : .8)), vary: p.vary, top: !liquid, visc: L?.visc, tension: L?.tension, stick: L?.metal || L?.visc === 0 ? 0 : .03 } }); this.fresh = true
  }
  spawn() { const w = new Worker(new URL('./sim.worker.js', import.meta.url), { type: 'module' }); w.onmessage = e => this.got(e.data); w.onerror = e => { console.error(e); this.busy = true }; return w }
  post(m, t) { this.worker?.postMessage(m, t ?? []) }
  got(m) {
    if (!this.on || this.lab) return; const p = PLAY[this.key]
    if (m.ready) { if (!this.fresh) return; this.fresh = false; this.count = m.n; if (p.kind === 'liquid') this.fluid.setup(m.n, m.d, LIQ[p.liq]); else { if (this.peb) { this.root.remove(this.peb); this.peb.dispose() } this.peb = pebbles(m.n, p.col); this.root.add(this.peb) } this.busy = false; this.steps = 0; this.onUI(); return }
    if (this.fresh || m.id !== this.job) return; const a = new Float32Array(m.buf); if (p.kind === 'liquid') this.fluid.update(a); else if (this.peb) { this.peb.instanceMatrix.array.set(a); this.peb.instanceMatrix.needsUpdate = true; this.peb.visible = true } this.spare = m.buf; this.shown = { q: m.q, pos: m.pos }; this.busy = false
    if (++this.steps === 45 && m.ms > 13 && this.n > 1500) { this.n = Math.round(this.n * clamp(10 / m.ms, .45, .85)); const q = this.q.clone(); const id = ++this.job, s = this.shape, L = LIQ[p.liq]; this.fresh = true; this.busy = true; this.spare = null; this.post({ init: { id, kind: p.kind, prof: s.prof, obs: this.baf ? s.baf : [], bound: s.bound, neck: s.neck, q: q.toArray(), fill: p.fill, n: Math.round(this.n * (p.kind === 'liquid' ? 1 : .8)), vary: p.vary, top: p.kind !== 'liquid', visc: L?.visc, tension: L?.tension, stick: .03 } }) }
  }

  // ---------------------------------------------------------- 每格
  frame(dt) {
    const S = this.stage; this.mats.time.value += dt; this.cam(1 - Math.exp(-dt * 6)); if (this.turn) { const t = this.turn; t.k = Math.min(1, t.k + dt / (this.reduce ? .01 : 1.1)); this.q.copy(Q().setFromAxisAngle(t.ax, Math.PI * ease(t.k))).multiply(t.a); if (t.k >= 1) this.turn = null }
    else if (!this.grab) { const l = this.w.length(); if (l > 1e-4) { this.q.premultiply(Q().setFromAxisAngle(this.w.clone().divideScalar(l), l * dt)); this.w.multiplyScalar(Math.exp(-dt * 2.6)) } } this.q.normalize()
    const f = V().copy(this.pos).multiplyScalar(this.grab ? -30 : -70); this.pv.addScaledVector(f, dt).multiplyScalar(Math.exp(-dt * 7)); this.pos.addScaledVector(this.pv, dt); if (this.pos.length() > .5) this.pos.setLength(.5)
    const pos = this.pos.clone(), q = this.q.clone(); if (this.shk > 0) { this.shk -= dt; const a = Math.min(1, this.shk * 2) * Math.min(1, (1.1 - this.shk) * 6), t = this.shk * 26; pos.x += Math.sin(t) * .17 * a; pos.y += Math.sin(t * 1.37 + 1) * .08 * a; q.premultiply(Q().setFromAxisAngle(V(0, 0, 1), Math.sin(t * .8) * .16 * a)) }
    if (this.lab) { this.hold.matrix.compose(pos, q, V(1, 1, 1)); this.hold.matrixWorldNeedsUpdate = true; this.lab.step(dt, S, q, pos); S.shadowDirty = 1 } else {
      this.acc += dt; if (!this.busy && this.count && this.acc > .006) { const g = 9 * GR[this.grav][1]; this.busy = true; const m = { q: q.toArray(), pos: pos.toArray(), g: [0, -g, 0], dt: Math.min(.05, this.acc), id: this.job, buf: this.spare }; this.acc = 0; const b = this.spare; this.spare = null; this.post(m, b ? [b] : []) }
      if (this.shown && this.steps) { q.fromArray(this.shown.q); pos.fromArray(this.shown.pos) } this.hold.matrix.compose(pos, q, V(1, 1, 1)); this.hold.matrixWorldNeedsUpdate = true; S.shadowDirty = 1; if (this.fluid) this.fluid.prepass(this.mats.time.value)
    }
    S.skyU.paper.value = document.body.classList.contains('light') ? 1 : 0
  }
  // ---------------------------------------------------------- 手勢
  bind() {
    const c = this.stage.r.domElement, P = new Map(); let pinch = 0
    c.addEventListener('pointerdown', e => {
      if (!this.on) return; P.set(e.pointerId, [e.clientX, e.clientY]); c.setPointerCapture?.(e.pointerId); if (P.size === 2) { const [a, b] = [...P.values()]; pinch = Math.hypot(a[0] - b[0], a[1] - b[1]); this.grab = null; return }
      const S = this.stage; this.w.set(0, 0, 0); this.turn = null; this.grab = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: performance.now() }
    })
    c.addEventListener('pointermove', e => {
      if (!this.on || !P.has(e.pointerId)) return; P.set(e.pointerId, [e.clientX, e.clientY]); if (P.size === 2) { const [a, b] = [...P.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) this.zoom = clamp(this.zoom * d / pinch, .5, 5); pinch = d; return }
      const g = this.grab, S = this.stage; if (!g) return; const dx = e.clientX - g.x, dy = e.clientY - g.y, now = performance.now(), dt = Math.max(.008, (now - g.t) / 1000); if (!g.moved && Math.hypot(e.clientX - g.x0, e.clientY - g.y0) < 5) return; g.moved = true; g.x = e.clientX; g.y = e.clientY; g.t = now
      // 抓住邊緣就像方向盤一樣轉，抓中間就往前後翻
      const s = S.shift, cx = (S.w - s.z + s.x) / 2, cy = (S.h - s.w + s.y) / 2, R = Math.min(S.w - s.x - s.z, S.h - s.y - s.w) * .5, px = e.clientX - cx, py = e.clientY - cy, L = Math.hypot(px, py), k = Math.min(1, L / R) ** 1.2, tan = L > 4 ? (px * dy - py * dx) / (L * L) : 0, roll = -tan * Math.min(1, L / (R * .35)) * k, ux = -py / (L || 1), uy = px / (L || 1), tg = dx * ux + dy * uy, rx = dx - ux * tg * k, ry = dy - uy * tg * k, sp = 3.0 / R / 1.6
      const v = V(ry * sp, rx * sp, roll).applyQuaternion(S.cam.quaternion), l = v.length(); if (l > 1e-6) this.q.premultiply(Q().setFromAxisAngle(v.clone().divideScalar(l), l)); this.w.lerp(v.divideScalar(dt), .5); if (this.w.length() > 9) this.w.setLength(9); { this.pv.x += dx / R * 5; this.pv.y -= dy / R * 5 }
    })
    const up = e => { if (!P.delete(e.pointerId) || !this.on) return; pinch = 0; const g = this.grab; this.grab = null; if (!g) return; if (performance.now() - g.t > 90) this.w.set(0, 0, 0) }
    addEventListener('pointerup', up); addEventListener('pointercancel', up); c.addEventListener('wheel', e => { if (!this.on) return; e.preventDefault(); this.zoom = clamp(this.zoom * Math.exp(-e.deltaY * .0011), .5, 5) }, { passive: false })
    addEventListener('keydown', e => { if (!this.on) return; if (e.key === 'Escape') { e.stopImmediatePropagation(); this.close() } else if (e.key === ' ' && !e.target.closest?.('button')) { e.preventDefault(); this.flip() } }, true)
  }
}
