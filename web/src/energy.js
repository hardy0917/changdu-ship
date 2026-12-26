// 能源演變：從化學火箭到中子星的九代能源。跟三艘船共用 3D 場景、材質與模型載入。
import * as THREE from 'three'
import { Stage } from './stage.js'
import { Materials } from './materials.js'
import { Model } from './model.js'
import { GEN, METRIC, TAG, fmt, raw } from './energy-data.js'
import D12 from './data/D12.json'
import K09 from './data/K09.json'
import N10 from './data/N10.json'
import { SHIPS } from './ship.js'
import { prep } from './prep.js'
import { Bench, playCard, playList } from './bench.js'
import { Slosh } from './slosh.js'
import { Layers, LayerCtl } from './layers.js'

const $ = s => document.querySelector(s), BASE = import.meta.env.BASE_URL, reduce = matchMedia('(prefers-reduced-motion:reduce)').matches, phone = () => innerWidth <= 820
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`)
for (const [id, d] of [['fusion', D12], ['hole', K09], ['neutron', N10]]) GEN.find(g => g.id === id).parts = d.parts.filter(p => !['spine', 'collar'].includes(p.id))
const S = { i: -1, part: null, metric: 'J', explode: 0, cut: true, labels: true, paper: false, mouse: null }, cur = { explode: 0, dim: 0, paper: 0 }
let bench, slosh, layers, lay, stage, mats, man, models = {}, tween = null, hover = null, labs = [], tick = 0, lastPick = 0, job = 0
const gen = () => GEN[S.i], model = () => models[gen()?.code], partOf = id => gen()?.parts.find(p => p.id === id)
const stats = a => a?.length ? `<div class="st">${a.map(([k, v]) => `<div><b${[...String(v)].reduce((n, c) => n + (c > '⺀' ? 1 : .56), 0) > 7.2 ? ' class="s"' : ''}>${esc(v)}</b><span>${esc(k)}</span></div>`).join('')}</div>` : ''

// ------------------------------------------------------------ 啟動
async function boot() {
  $('#ships').innerHTML = SHIPS.map(s => `<button data-ship="${s.key}" aria-pressed="false"><b>${s.name}</b></button>`).join('') + '<button aria-pressed="true" data-gen="-1"><b>能源<i>演變</i></b></button>'
  const [defs, m] = await Promise.all([fetch(`${BASE}materials.json`).then(r => r.json()), fetch(`${BASE}models/manifest.json`, { cache: 'no-cache' }).then(r => r.json())]); man = m
  Model.soft = !reduce; stage = new Stage($('#gl')); mats = new Materials(defs, BASE, Math.min(8, stage.r.capabilities.getMaxAnisotropy()))
  mats.r = stage.r; mats.pump(); stage.busy = () => mats.pumping || Object.values(models).some(o => o.loading); slosh = new Slosh(stage, reduce); bench = new Bench({ stage, mats, reduce, onUI: () => ui(), info: (c, k) => partOf(k), onClose: quiet => { if (!quiet) { put(); bar(); ui(); layout() } } }); bench.codes = GEN.map(g => g.code)
  layers = new Layers({ stage, reduce }); lay = new LayerCtl(layers, { model, part: () => S.part, expose: p => { if (S.cut && model().parts.get(p)?.objs.every(q => q.cut)) S.cut = false }, ready: () => model()?.cut === S.cut, pose: layPose, fly: v => fly(v, 1.1), ui: () => ui(), put, back: () => S.part && reveal(S.part) })
  $('#gens').innerHTML = GEN.map((g, i) => `<button data-gen="${i}" title="${g.name}"><i>${i + 1}</i><b>${g.short}</b></button>`).join('')
  bind(); const h = hash(); S.metric = h.metric; await open(h.i, h.part, true); if (h.play && h.part) playGo(`${gen().code}.${h.part}.${h.play}`); $('#load').classList.add('off'); setTimeout(() => $('#load').remove(), 900); requestAnimationFrame(loop)
}
function hash() { const [a, p, play] = decodeURIComponent(location.hash.slice(1)).split('.'), i = GEN.findIndex(g => g.id === a); return { i, part: i >= 0 && GEN[i].parts.some(q => q.id === p) ? p : null, play, metric: METRIC.some(m => m.id === a) ? a : 'J' } }

// ------------------------------------------------------------ 換一代
/** 把零件拿起來玩 */
async function playGo(k) { if (!k) return bench.close(); const [c, p, m] = k.split('.'), i = GEN.findIndex(g => g.code === c); if (bench.on && (i !== S.i || m === 'take')) { bench.close(true); layout() } if (i !== S.i) await open(i); if (S.i !== i || !models[c]?.ready) return; if (S.part !== p) { lay.off(); S.part = p } hover = null; S.mouse = null; $('#tip').hidden = true; if (m === 'take' || !bench.open(models[c], p)) { ui(); return void lay.run('open') } lay.off(); layout(); history.replaceState(null, '', `#${gen().id}.${p}.flow`) }
function layPose() { const d = stage.cam.position.clone().sub(stage.ctl.target).normalize(); if (layers.ax === 1 && d.y < .34) { d.y = 0; d.normalize().multiplyScalar(.94); d.y = .34 } return fit(d, layers, 0, .8, .9) }
async function open(i, part = null, first = false) {
  if (bench.on) bench.close(true); lay.off()
  const tk = ++job; if (i === S.i && !first) { if (S.part) pick(null); return }
  S.i = i; S.part = null; S.explode = cur.explode = 0; S.cut = true; hover = null; $('#tip').hidden = true; tween = null; document.body.classList.toggle('ov', i < 0); $('#panel').scrollTop = 0; put(); ui(); layout()
  for (const o of Object.values(models)) o.root.visible = false; if (i < 0) return
  const g = gen(), o = models[g.code] ??= Object.assign(new Model(g.code, man[g.code], mats, BASE), {}); if (!o.root.parent) { stage.scene.add(o.root); stage.pickScene.add(o.proxy) }
  const tot = o.size(['ext', 'int', 'all']); if (tot) { let n = 0; const b = $('#busy'), up = () => { if (tk !== job) return; b.hidden = false; b.firstChild.style.width = `${n / tot * 100}%`; b.lastChild.textContent = `載入${g.name} ${(n / 1e6).toFixed(1)} / ${(tot / 1e6).toFixed(1)} MB` }; up(); try { await o.load(['ext', 'int', 'all'], k => { n += k; up() }) } finally { if (tk === job) b.hidden = true } }
  if (tk !== job) return; slosh.add(o); if (!o.prepped) { const b = $('#busy'); b.hidden = false; b.firstChild.style.width = '100%'; b.lastChild.textContent = '正在準備畫面'; o.root.visible = false; try { await prep(o, stage, mats) } finally { if (tk === job) b.hidden = true } if (tk !== job) return }
  o.root.visible = true; o.moveTo(0); o.pose(0, S.cut, 0); rig(o); const R = radius(o) * 1.3; stage.frameLight(new THREE.Vector3(), R); stage.setLights(o.meta.lights, new THREE.Vector3(), g.id === 'neutron' ? .8 : 1); stage.scene.environmentIntensity = 1.05
  labels(); const p = home(); stage.ctl.target.copy(p.t); stage.cam.position.copy(p.t).addScaledVector(p.d.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), -.35), p.r * 1.4); stage.cam.lookAt(p.t); fly(p, 1.7); bar()
  if (part && tk === job) pick(part)
}
const put = () => history.replaceState(null, '', S.i < 0 ? (S.metric === 'J' ? location.pathname : `#${S.metric}`) : `#${gen().id}${S.part ? '.' + S.part : ''}${layers?.on ? '.take' : ''}`)
function radius(o) { if (o._r) return o._r; const b = new THREE.Box3(); o.root.updateMatrixWorld(true); for (const q of o.objs) for (const m of q.meshes) { if (m.isInstancedMesh) { const s = m.boundingSphere.clone().applyMatrix4(m.matrixWorld); b.expandByPoint(s.center.clone().addScalar(s.radius * .6)); b.expandByPoint(s.center.clone().addScalar(-s.radius * .6)) } else { m.geometry.computeBoundingBox(); b.union(m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld)) } } return o._r = b.getSize(new THREE.Vector3()).length() / 2 }
/** 選零件：外框標出來，鏡頭靠過去 */
function pick(id, fromView) { if (fromView && id && id === S.part) return void lay.tap(); lay.off(); S.part = id && id !== S.part ? id : null; put(); ui(); $('#panel').scrollTop = 0; if (fromView) return; if (S.part) reveal(S.part); else fly(home(), 1.1) }
function reveal(id) {
  const o = model(), P = o?.parts.get(id); if (!P) return; if (S.cut && P.objs.every(q => q.cut)) S.cut = false
  const b = new THREE.Box3(), t = new THREE.Box3(); o.root.updateMatrixWorld(true); for (const q of P.objs) { if (S.cut && q.cut) continue; for (const m of q.meshes) { if (m.isInstancedMesh) { m.computeBoundingBox(); t.copy(m.boundingBox) } else { m.geometry.computeBoundingBox(); t.copy(m.geometry.boundingBox) } b.union(t.applyMatrix4(m.matrixWorld)) } } if (b.isEmpty()) return
  const c = b.getCenter(new THREE.Vector3()), r = b.getSize(new THREE.Vector3()).length() / 2, h = home(), a = o.anchor(id, new THREE.Vector3()); if (a && r > h.r * .12) c.lerp(a, .35)
  const free = 1 - stage.shift.z / stage.w; fly({ t: c, d: stage.cam.position.clone().sub(stage.ctl.target).normalize(), r: THREE.MathUtils.clamp(r * 3.4 / Math.sqrt(free), h.r * .2, h.r * 1.05) }, 1.2)
}

// ------------------------------------------------------------ 視角
const dir = v => { const a = v.az * Math.PI / 180, e = v.el * Math.PI / 180; return new THREE.Vector3(Math.cos(a) * Math.cos(e), Math.sin(e), -Math.sin(a) * Math.cos(e)) }
function home() {
  const o = model(), V = o.meta.views, ex = S.explode > .35, v = (ex && V.find(q => q.name === 'ex')) || V.find(q => q.name === 'cut') || V[0], d = dir(v); return fit(d, o, S.explode, ex ? .8 : .86, .88) ?? { t: new THREE.Vector3(v.target[0], v.target[2], -v.target[1]), d, r: stage.dist(v) }
}
/** 沿方向 d 自動取景，剛好裝進可視區 */
function fit(d, o, e, mx, my) {
  const sh = stage.shift, H = Math.tan(stage.cam.fov * Math.PI / 360), tx = H * stage.w / stage.h * (stage.w - sh.x - sh.z) / stage.w * mx, ty = H * (stage.h - sh.y - sh.w) / stage.h * my, r = new THREE.Vector3(0, 1, 0).cross(d).normalize(), u = d.clone().cross(r), P = []
  for (const [x, y, z] of o.points(e, S.cut)) P.push([x * r.x + y * r.y + z * r.z, x * u.x + y * u.y + z * u.z, x * d.x + y * d.y + z * d.z]); if (!P.length) return null
  const z0 = P.reduce((s, p) => s + p[2], 0) / P.length; let cx = 0, cy = 0, R = 0
  for (let k = 0; k < 6; k++) { R = 0; for (const p of P) R = Math.max(R, p[2] - z0 + Math.max(Math.abs(p[0] - cx) / tx, Math.abs(p[1] - cy) / ty)); let a = 1e9, b = -1e9, c = 1e9, f = -1e9; for (const p of P) { const w = R - p[2] + z0; a = Math.min(a, (p[0] - cx) / w); b = Math.max(b, (p[0] - cx) / w); c = Math.min(c, (p[1] - cy) / w); f = Math.max(f, (p[1] - cy) / w) } cx += (a + b) / 2 * R; cy += (c + f) / 2 * R }
  return { t: r.multiplyScalar(cx).addScaledVector(u, cy).addScaledVector(d, z0), d, r: R }
}
function fly(p, dur = 1.5) {
  if (reduce) dur = .01; const c = stage.cam, t0 = stage.ctl.target.clone(), o = c.position.clone().sub(t0), r0 = o.length(), s0 = new THREE.Spherical().setFromVector3(o), s1 = new THREE.Spherical().setFromVector3(p.d); let dth = s1.theta - s0.theta; dth = ((dth + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI
  tween = { k: 0, dur, f: k => { const e = k < .5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2; stage.ctl.target.lerpVectors(t0, p.t, e); const r = Math.exp(THREE.MathUtils.lerp(Math.log(r0), Math.log(p.r), e)); c.position.setFromSpherical(new THREE.Spherical(r, THREE.MathUtils.lerp(s0.phi, s1.phi, e), s0.theta + dth * e)).add(stage.ctl.target) } }
}
function layout() { const m = phone(); stage.setFree(0, m ? 64 : 76, m ? 0 : $('#panel').offsetWidth, m ? innerHeight * .42 + 112 : $('#tools').offsetHeight + 6) }

// ------------------------------------------------------------ 會動的部分
const BLEND = { swarm: [[8, 0], [62, 20], [-58, 60], [28, 100], [88, 140], [-24, 30]] }, RATE = [.09, .07, -.07, .055, .05, -.042]
function rig(o) {
  if (o.rig) return; o.rig = { swarm: [], blast: [], push: [] }
  for (const q of o.objs) {
    if (o.code === 'P06' && q.name.startsWith('swarm')) { const k = +q.name[5], [inc, node] = BLEND.swarm[k].map(v => v * Math.PI / 180), n = new THREE.Vector3(0, 0, 1).applyAxisAngle(new THREE.Vector3(1, 0, 0), inc).applyAxisAngle(new THREE.Vector3(0, 0, 1), node); o.rig.swarm.push({ q, ax: new THREE.Vector3(n.x, n.z, -n.y), w: RATE[k] }) }
    if (o.code === 'P04') { if (q.part === 'blast') o.rig.blast.push(q); if (q.part === 'plate') o.rig.push.push([q, 1]); if (q.part === 'bags') o.rig.push.push([q, .5]) }
  }
}
const mv = new THREE.Matrix4()
function animate(o) {
  if (!o.rig || reduce) return; const t = mats.time.value
  for (const s of o.rig.swarm) { s.q.sp.matrix.makeRotationAxis(s.ax, t * s.w); s.q.sp.matrixWorldNeedsUpdate = true }
  if (o.rig.blast.length) {      // 每 1.4 秒引爆一次：閃光往外擴，推板被打一下再彈回來
    const on = cur.explode < .02 && S.part !== 'blast', p = on ? (t % 1.4) / 1.4 : .16, k = .25 + 1.0 * Math.min(1, p / .16), vis = !on || p < .42
    for (const q of o.rig.blast) { mv.makeTranslation(-36, 0, 0); q.sp.matrix.copy(mv).scale(new THREE.Vector3(k, k, k)).multiply(new THREE.Matrix4().makeTranslation(36, 0, 0)); if (!on) q.sp.matrix.identity(); q.sp.visible = vis; q.sp.matrixWorldNeedsUpdate = true }
    const hit = on && p > .12 ? Math.exp(-(p - .12) * 5) * Math.sin(Math.min(1, (p - .12) / .1) * Math.PI / 2) * 1.6 : 0; for (const [q, w] of o.rig.push) { q.sp.matrix.makeTranslation(hit * w, 0, 0); q.sp.matrixWorldNeedsUpdate = true }
  }
}

// ------------------------------------------------------------ 說明欄與工具列
function ui() { if (bench?.on) { const P = $('#panel'), y = P.dataset.b === bench.key ? P.scrollTop : 0; P.innerHTML = bench.panel(); P.scrollTop = y; P.dataset.b = bench.key; return } $('#panel').dataset.b = ''; $('#panel').innerHTML = S.i < 0 ? overview() : S.part ? partPage() : genPage(); bar(); if (S.i < 0) chart(); else labels() }
const tagOf = g => `<span class="tg" style="--c:${TAG[g.tag][1]}">${TAG[g.tag][0]}</span>`
function overview() {
  const m = METRIC.find(q => q.id === S.metric)
  return `<h2>能源演變</h2><p class="tag">從燒燃料，到用一整顆中子星</p><p>船要飛得更遠、更大，就得換更厲害的能源。這裡把九代能源排成一列，每一代都解決上一代卡住的問題。點任何一代，可以看引擎內部，也可以拆開。</p>
    <h3>${m.head}</h3>${m.text.map(t => `<p>${t}</p>`).join('')}<p class="note">${m.note}圖的刻度每一格差很多倍，實際差距比看起來大得多。</p>
    <button class="how2" data-gen="0"><b>從第一代開始看</b><span>化學火箭，到今天還在用</span></button>
    <h3>九代能源 <small>由舊到新</small></h3><ol class="pl">${GEN.map((g, i) => `<li><button data-gen="${i}"><i>${i + 1}</i><b>${g.name}</b><span>${g.tagline}</span></button></li>`).join('')}</ol>
    <h3>哪些是真的</h3><dl class="lg">${[['real', '化學火箭和電推，現在的太空船就在用。'], ['test', '核分裂在地面試過車，核脈衝用普通炸藥飛過小模型。'], ['idea', '物理上說得通，但還沒有人做出來。數字取自公開的研究或推算。'], ['sf', '黑洞和中子星引擎，是北冥號與圖南號的故事設定。']].map(([k, t]) => `<div><dt>${tagOf({ tag: k })}</dt><dd>${t}</dd></div>`).join('')}</dl>`
}
function genPage() {
  const g = gen(), i = S.i, a = GEN[i - 1], b = GEN[i + 1], mx = Math.max(...g.fuels.map(f => f[1] ?? 0))
  const st = [[g.sun ? '1 公斤從陽光得到的能量' : '1 公斤夠一個家庭用', fmt.J(g.J)], [g.light ? '帆船的速度' : g.ve >= 2.9e4 ? '噴速' : '噴速，每秒', fmt.ve(g.ve)], ['飛到比鄰星', `約 ${fmt.trip(METRIC[2].get(g))}`], [g.id === 'dyson' ? '接住 1% 的功率' : '輸出功率', fmt.W(g.W)]]
  return `<button class="back" data-gen="-1">‹ 九代總覽</button><h2>${i + 1}. ${g.name}</h2><p class="tag">${g.tagline}</p><p class="tl">${tagOf(g)}<span>${g.when}</span></p><p>${g.intro}</p>${stats(st)}
    <h3>怎麼運作</h3><ol class="mk">${g.how.map(([t, d]) => `<li><b>${t}</b><span>${d}</span></li>`).join('')}</ol>
    <h3>${g.fuels.length > 1 ? '用過或想過的燃料' : '燃料'} <small>每公斤能量，焦耳</small></h3><ul class="use">${g.fuels.map(([n, v, t]) => `<li><i style="--c:${TAG[g.tag][1]}"></i><b>${n}</b><em>${v ? raw(v) : ''}</em><span>${t}</span>${v ? `<u style="--w:${v / mx * 100}%;--c:${TAG[g.tag][1]}"></u>` : ''}</li>`).join('')}</ul>${g.fuelNote ? `<p class="etc">${g.fuelNote}</p>` : ''}
    ${a ? `<h3>跟上一代比</h3>${stats([[`能量，比${a.short}`, times(g.J / a.J)], [`${g.light || a.light ? '速度' : '噴速'}，比${a.short}`, times(g.ve / a.ve)]])}` : ''}
    <h3>卡在哪裡</h3><p>${g.limit}</p>${b ? `<button class="how2" data-gen="${i + 1}"><b>下一代：${b.name}</b><span>${g.next}</span></button>` : '<button class="how2" data-gen="-1"><b>回到九代總覽</b><span>把九代排在一起，比能量、速度和力氣</span></button>'}
    ${g.ship ? `<button class="how2 lay" data-to="./${g.ship[0] === 'changdu' ? '' : `?ship=${g.ship[0]}`}#${g.ship[1]}"><b>到${g.ship[2]}看這具引擎</b><span>${g.ship[3]}</span></button>` : ''}
    ${playList([g.code], () => '點開來玩')}<h3>零件 <small>${g.parts.length} 項，點一下看說明</small></h3><ol class="pl">${g.parts.map((p, k) => `<li><button data-part="${p.id}"><i>${k + 1}</i><b>${esc(p.name)}</b><span>${esc(p.role)}</span></button></li>`).join('')}</ol>${a ? `<div class="nav"><button data-gen="${i - 1}">上一代<br><b>${a.name}</b></button>${b ? `<button data-gen="${i + 1}">下一代<br><b>${b.name}</b></button>` : ''}</div>` : ''}`
}
const times = x => x >= 1.05 ? `${fmt.trip(x).replace(/ ?年$/, '')} 倍` : x > .95 ? '一樣' : `${+(x * 100).toPrecision(2)}%`
function partPage() { const g = gen(), L = g.parts, k = L.findIndex(p => p.id === S.part), p = L[k], a = L[(k - 1 + L.length) % L.length], b = L[(k + 1) % L.length]; return `<button class="back" data-part="">‹ ${g.name}</button><h2>${esc(p.name)}</h2><div class="role">${esc(p.role)}</div>${lay.card()}<p>${esc(p.desc)}</p>${playCard(g.code, p.id)}${stats(p.specs)}<div class="nav"><button data-part="${a.id}">上一個<br><b>${esc(a.name)}</b></button><button data-part="${b.id}">下一個<br><b>${esc(b.name)}</b></button></div>` }
function bar() {
  $('#exr').value = S.explode; $('#exr').style.setProperty('--v', `${S.explode * 100}%`); $('#exo').textContent = `${Math.round(S.explode * 100)}%`; $('#cut').setAttribute('aria-pressed', S.cut); $('#lab').setAttribute('aria-pressed', S.labels); $('#bg').setAttribute('aria-pressed', S.paper); document.body.classList.toggle('light', S.paper && S.i >= 0); $('#cut').hidden = !!model()?.ready && !model().objs.some(o => o.cut)
  document.querySelectorAll('#gens button').forEach((b, i) => { b.setAttribute('aria-current', i === S.i); if (i === S.i && phone()) b.parentNode.scrollTo({ left: b.offsetLeft - innerWidth / 2 + b.offsetWidth / 2, behavior: 'smooth' }) }); document.title = S.i < 0 ? '能源演變：從化學火箭到中子星' : `${gen().name}｜能源演變`
}

// ------------------------------------------------------------ 九代總覽圖（對數長條）
function chart() {
  const m = METRIC.find(q => q.id === S.metric), el = $('#chart'), L = x => Math.log10(x), h = x => (L(x) - L(m.lo)) / (L(m.hi) - L(m.lo)) * 100
  if (!el.firstChild) el.innerHTML = `<div class="tabs" role="group" aria-label="比什麼">${METRIC.map(q => `<button data-metric="${q.id}">${q.name}</button>`).join('')}</div><div class="cols">${GEN.map((g, i) => `<button data-gen="${i}" class="col"><span class="tr"><u></u><img src="${BASE}thumbs/${g.code === 'D12' ? 'D12' : `e-${g.id}`}.jpg" alt=""><em></em></span><b><i>${i + 1}</i>${g.name}</b>${tagOf(g)}</button>`).join('')}</div>`
  el.querySelectorAll('[data-metric]').forEach(b => b.setAttribute('aria-pressed', b.dataset.metric === S.metric))
  el.querySelectorAll('.col').forEach((c, i) => { const g = GEN[i], v = m.get(g); c.style.setProperty('--h', h(v)); c.style.setProperty('--c', TAG[g.tag][1]); c.classList.toggle('sun', m.id === 'J' && !!(g.sun || g.light)); c.querySelector('em').textContent = fmt[m.id](v) })
}

// ------------------------------------------------------------ 標籤
const v3 = new THREE.Vector3(), clamp = (x, a, b) => Math.min(b, Math.max(a, x))
function labels() {
  const L = $('#labels'), g = gen(); labs = g ? g.parts.map((p, i) => ({ id: p.id, no: i + 1, name: p.name })) : []
  L.innerHTML = labs.map((l, i) => `<button class="lb ${l.id === S.part ? 'on' : ''}" data-l="${i}" style="visibility:hidden"><i>${l.no}</i><span>${esc(l.name)}</span></button>`).join(''); $('#lines').innerHTML = labs.map(l => `<polyline class="${l.id === S.part ? 'on' : ''}"/><circle r="2.5" class="${l.id === S.part ? 'on' : ''}"/>`).join('')
  labs.forEach((l, i) => { l.el = L.children[i]; l.ln = $('#lines').children[i * 2]; l.pt = $('#lines').children[i * 2 + 1]; l.w = l.el.offsetWidth; l.y = null })
}
function draw() {
  const o = model(), W = stage.w - stage.shift.z, T = stage.shift.y + 14, B = stage.h - stage.shift.w - 26, vis = []
  for (const l of labs) { let ok = S.labels && o?.ready && o.root.visible && !(phone() && l.id !== S.part) && !!o.anchor(l.id, v3); if (ok) { v3.project(stage.cam); l.x = (v3.x * .5 + .5) * stage.w; l.py = (-v3.y * .5 + .5) * stage.h; ok = v3.z < 1 && l.x > 8 && l.x < W - 8 && l.py > 40 && l.py < stage.h - stage.shift.w } l.el.style.visibility = l.ln.style.visibility = l.pt.style.visibility = ok ? '' : 'hidden'; if (ok) vis.push(l) }
  if (phone()) { for (const l of vis) { l.tx = clamp(l.x - 12, 10, W - l.w - 10); l.ty = Math.max(T, l.py - 90); place(l, l.tx + 11, l.ty + 24, true) } return }
  const side = [[], []]; vis.sort((a, b) => a.x - b.x).forEach((l, i) => side[i < vis.length / 2 ? 0 : 1].push(l))
  side.forEach((a, s) => { a.sort((p, q) => p.py - q.py); const h = 32, n = a.length; if (!n) return; const y = a.map(l => l.py); for (let k = 0; k < 24; k++) { for (let i = 1; i < n; i++) { const d = h - (y[i] - y[i - 1]); if (d > 0) { y[i] += d / 2; y[i - 1] -= d / 2 } } y[0] = Math.max(T, y[0]); y[n - 1] = Math.min(B, y[n - 1]) } for (let i = 1; i < n; i++) y[i] = Math.max(y[i], y[i - 1] + h * .82)
    a.forEach((l, i) => { l.tx = s ? W - l.w - 18 : 18; l.ty = y[i] - 14; l.el.classList.toggle('r', !!s); place(l, s ? l.tx - 6 : l.tx + l.w + 6, y[i]) }) })
}
function place(l, ex, ey, up) { l.y = l.y == null ? l.ty : l.y + (l.ty - l.y) * .25; const d = l.y - l.ty, kx = up ? ex : ex + (l.x > ex ? 1 : -1) * Math.min(26, Math.abs(l.x - ex) * .5); l.el.style.transform = `translate(${l.tx.toFixed(1)}px,${l.y.toFixed(1)}px)`; l.ln.setAttribute('points', `${ex},${ey + d} ${kx},${up ? (ey + l.py) / 2 : ey + d} ${l.x},${l.py}`); l.pt.setAttribute('cx', l.x); l.pt.setAttribute('cy', l.py) }

// ------------------------------------------------------------ 互動
function bind() {
  document.addEventListener('click', e => { const t = e.target.closest('[data-gen],[data-part],[data-metric],[data-ship],[data-to],[data-play],[data-lay]'); if (!t) return; const d = t.dataset; if ('play' in d) return void playGo(d.play); if (d.lay) return void lay.run(d.lay); if (bench.on && !d.ship && !d.to) bench.close(true); if (d.to) location.href = d.to; else if (d.ship) location.href = `./${d.ship === 'changdu' ? '' : `?ship=${d.ship}`}`; else if (d.metric) { S.metric = d.metric; put(); ui() } else if ('part' in d) pick(d.part || null); else open(+d.gen) })
  for (const e of ['hashchange', 'popstate']) addEventListener(e, () => { const h = hash(); S.metric = h.metric; if (h.i !== S.i) open(h.i, h.part); else { S.part = h.part; ui() } }); addEventListener('resize', () => { stage.resize(); layout(); if (S.i >= 0 && model()?.ready && !bench.on) fly(home(), .4) })
  $('#home').onclick = () => open(-1); $('#cut').onclick = () => { if (layers.on) { lay.off(); put(); ui() } S.cut = !S.cut; bar(); fly(home(), 1.1) }; $('#lab').onclick = () => { S.labels = !S.labels; bar() }; $('#bg').onclick = () => { S.paper = !S.paper; bar() }; $('#prev').onclick = () => open(S.i - 1); $('#next').onclick = () => open(S.i === GEN.length - 1 ? -1 : S.i + 1)
  $('#exr').addEventListener('input', e => { if (layers.on) { lay.off(); put(); ui() } S.explode = +e.target.value; bar() }); $('#exr').addEventListener('change', () => fly(home(), 1))
  $('#labels').addEventListener('click', e => { const l = labs[e.target.closest('.lb')?.dataset.l]; if (l) pick(l.id) }); for (const [q, f] of [['#labels', t => labs[t.closest('.lb')?.dataset.l]?.id], ['#panel', t => t.closest('.pl [data-part]')?.dataset.part]]) { $(q).addEventListener('pointerover', e => { hover = f(e.target) ?? null }); $(q).addEventListener('pointerleave', () => hover = null) }
  addEventListener('keydown', e => { if (e.target.matches('input') && e.key.startsWith('Arrow')) return; if (e.key === 'Escape') S.part ? pick(null) : S.i >= 0 && open(-1); else if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { const s = e.key === 'ArrowRight' ? 1 : -1; if (S.part) { const L = gen().parts, k = L.findIndex(p => p.id === S.part); pick(L[(k + s + L.length) % L.length].id) } else open(clamp(S.i + s, -1, GEN.length - 1)) } })
  const c = $('#gl'); let dn = null, moved = false; c.addEventListener('pointerdown', e => { dn = [e.clientX, e.clientY]; moved = false }); c.addEventListener('pointermove', e => { const m = [e.clientX, e.clientY]; if (dn && Math.hypot(m[0] - dn[0], m[1] - dn[1]) > 5) moved = true; S.mouse = dn || e.pointerType === 'touch' ? null : m }); c.addEventListener('pointerleave', () => { S.mouse = null; hover = null; $('#tip').hidden = true })
  addEventListener('pointerup', e => { const d = dn; dn = null; if (!d || moved || e.target !== c || bench.on || S.i < 0 || !model()?.ready) return; const p = at(e.clientX, e.clientY); if (p) pick(p.id, true); else if (S.part) pick(null) }); stage.ctl.addEventListener('start', () => { tween = null })
}
const at = (x, y) => { const o = model(); for (const q of Object.values(models)) q.syncProxy(); const P = Model.byId.get(stage.pick(x, y)); return P?.model === o ? partOf(P.part) : null }
const prox = id => { const o = model(), out = []; if (id && layers.on && layers.part === id) return layers.proxies; if (id && o?.ready) for (const q of o.parts.get(id)?.objs ?? []) if (q.sp.visible) out.push(...q.proxies.filter(p => p.visible)); return out }

// ------------------------------------------------------------ 每格
let last = 0, fr = 0
function loop(ms) {
  requestAnimationFrame(loop); const raw = ms - last, dt = Math.min(.1, raw / 1000 || .016); last = ms; if (S.i < 0) return; if (bench.on) { bench.frame(dt); stage.render(dt); stage.adapt(raw); return } const o = model(); if (!o?.ready || !o.root.visible) { stage.render(dt); return }
  const k = 1 - Math.exp(-dt * 5.5); if (tween) { tween.k = Math.min(1, tween.k + dt / tween.dur); tween.f(tween.k); if (tween.k >= 1) tween = null } stage.ctl.update(dt); mats.time.value += dt
  cur.explode += (S.explode - cur.explode) * k; if (Math.abs(S.explode - cur.explode) < 5e-4) cur.explode = S.explode; if (o.pose(cur.explode, S.cut, 0) | o.tick(dt)) tick = 4; animate(o); layers.tick(dt); slosh.tick(dt, S.explode - cur.explode); if (tick > 0) { tick--; stage.shadowDirty = 1 }
  cur.paper = S.paper ? 1 : 0; stage.skyU.paper.value = cur.paper; cur.dim += ((S.part ? 1 : 0) - cur.dim) * k; stage.focus.uniforms.get('dim').value = cur.dim * .82; stage.focus.uniforms.get('odim').value = 0
  if (S.mouse && !tween && ms - lastPick > 90 && !(S.mouse[0] === loop.x && S.mouse[1] === loop.y)) { lastPick = ms; [loop.x, loop.y] = S.mouse; const p = at(...S.mouse), t = $('#tip'); hover = p?.id ?? null; $('#gl').classList.toggle('hot', !!p); t.hidden = !p; if (p) { t.innerHTML = `<b>${esc(p.name)}</b>${p.id !== S.part ? esc(p.role) : layers.on ? layers.k < layers.n - 1 ? '點一下，再開一層' : '點一下，合起來' : '點一下，打開第一層'}`; t.style.transform = `translate(${Math.min(S.mouse[0] + 16, innerWidth - 290)}px,${Math.min(S.mouse[1] + 18, innerHeight - 90)}px)` } }
  o.syncProxy(); stage.drawMask(prox(S.part), hover && hover !== S.part ? prox(hover) : []); stage.render(dt); draw()
  if (++fr > 60) stage.adapt(raw)
}
window.__en = { get bench() { return bench }, get slosh() { return slosh }, get layers() { return layers }, get lay() { return lay }, playGo, S, open, pick, get stage() { return stage }, models, GEN }
boot().catch(e => { console.error(e); $('#lt').textContent = `載入失敗：${e.message}` })
