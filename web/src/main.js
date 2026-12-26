import * as THREE from 'three'
import { Stage } from './stage.js'
import { Materials } from './materials.js'
import { Model } from './model.js'
import { Flows } from './flows.js'
import { MODULES, SIL, HERO, FLOWS, TUNE, CFG, OTHERS, SHIPS, STAGES, STEPS, BOTS } from './ship.js'
import { HOWTO } from './ship-a.js'
import { Build } from './build.js'
import { BuildK } from './build-k.js'
import { BuildN } from './build-n.js'
import { Ruler } from './ruler.js'
import { Blueprint } from './blueprint.js'
import { Bom } from './bomview.js'
import { MAT } from './bom.js'
import { prep } from './prep.js'
import { tickNext } from './materials.js'
import { Bench, playCard, playList } from './bench.js'
import { Slosh } from './slosh.js'
import { Layers, LayerCtl } from './layers.js'

const $ = s => document.querySelector(s), BASE = import.meta.env.BASE_URL, reduce = matchMedia('(prefers-reduced-motion:reduce)').matches
const INFO = Object.fromEntries(Object.entries(import.meta.glob('./data/*.json', { eager: true, import: 'default' })).map(([k, v]) => [k.match(/([A-Z]\d\d)\.json/)[1], v]))
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`)
const POS = Object.fromEntries(MODULES.map(m => [m.id, m])), IDS = MODULES.map(m => m.id)
const AX = CFG.axis, XC = CFG.cmp
const S = { level: 'ship', code: null, part: null, explode: 0, cut: false, spin: true, labels: true, paper: { space: false, detail: true }, flow: null, cmp: false, mat: null }
const cur = { explode: 0, paper: 0, spinA: 0, spinB: 0, dim: 0, odim: 0 }
let bench, slosh, layers, lay, bom, build, stage, mats, man, models = {}, flows, hover = null, tween = null, ready = false, lastPick = 0
const partInfo = (code, id) => INFO[code]?.parts.find(p => p.id === id)
const partNo = (code, id) => INFO[code]?.parts.findIndex(p => p.id === id) + 1

// ------------------------------------------------------------ 啟動
async function boot() {
  document.title = CFG.title; $('#home b').textContent = $('#load h1').textContent = CFG.name; $('#gl').setAttribute('aria-label', `${CFG.name} 3D 模型`); $('#ships').innerHTML = SHIPS.map(s => `<button data-ship="${s.key}" aria-pressed="${s.key === CFG.key}"><b>${s.name}</b><span>${s.size}</span></button>`).join('') + '<button data-ship="energy" aria-pressed="false"><b>能源<i>演變</i></b></button>'
  const [defs, m] = await Promise.all([fetch(`${BASE}materials.json`).then(r => r.json()), fetch(`${BASE}models/manifest.json`, { cache: 'no-cache' }).then(r => r.json())]); man = m
  Model.soft = !reduce; stage = new Stage($('#gl')); mats = new Materials(defs, BASE, Math.min(8, stage.r.capabilities.getMaxAnisotropy())); flows = new Flows(stage.overScene); mats.r = stage.r; mats.pump(); stage.busy = () => mats.pumping || Object.values(models).some(o => o.loading); slosh = new Slosh(stage, reduce)
  for (const q of MODULES) if (man[q.id]) { const o = models[q.id] = new Model(q.id, man[q.id], mats, BASE); o.x0 = q.id === AX ? 0 : q.x; o.moveTo(o.x0); o.root.visible = q.id !== AX; stage.scene.add(o.root); stage.pickScene.add(o.proxy) }
  for (const c in man) INFO[c] ??= { id: c, name: c, tagline: '', summary: '', stats: [], parts: man[c].parts.map(id => ({ id, name: id, role: '', desc: '' })) }
  if (man[XC]) { const o = models[XC] = new Model(XC, man[XC], mats, BASE); o.x0 = 0; o.root.position.set(...CFG.cmpPos); o.root.updateMatrix(); o.root.visible = false; stage.scene.add(o.root); stage.pickScene.add(o.proxy) } else $('#cmp').hidden = true
  build = new ({ beiming: BuildK, tunan: BuildN }[CFG.key] ?? Build)({ stage, models, mats, man, base: BASE }); buildStrip(); buildFlows(); bom = new Bom(CFG.key, { mats, INFO, IDS, AX, STAGES, stats }); bom.build(stage.scene); bind(); layout()
  const list = IDS.filter(i => models[i] && i !== AX), tot = list.reduce((s, i) => s + models[i].size(['ext']), 0); let n = 0
  const deep = parseHash(); await Promise.all(list.map(i => models[i].load(['ext'], b => { n += b; $('#lb').style.width = `${n / tot * 100}%`; $('#lt').textContent = `正在載入船體 ${(n / 1e6).toFixed(1)} / ${(tot / 1e6).toFixed(1)} MB` })))
  $('#lt').textContent = '正在準備畫面'; for (const i of list) await prep(models[i], stage, mats)
  bench = new Bench({ stage, mats, reduce, onUI: () => ui(), info: (c, k) => partInfo(c, k), onClose: quiet => { if (!quiet) { put(); bar(); ui(); layout(); lights() } } }); bench.codes = Object.keys(INFO).filter(c => IDS.includes(c) || IDS.includes(INFO[c].host))
  layers = new Layers({ stage, reduce }); lay = new LayerCtl(layers, { model: () => S.level === 'ship' ? null : models[S.code], part: () => S.part, expose, ready: () => !models[S.code]?.wait && models[S.code]?.cut === S.cut && slide.f === slide.to, pose: layPose, fly: v => fly(v, 1.1), ui: () => ui(), put: () => put(), back: () => S.part && reveal(S.part) })
  const v = shipView(); place({ ...v, dist: v.dist * 1.35, az: v.az - 26, el: v.el + 8 }); await tickNext(); stage.render(.016); await tickNext(); ready = true; mats.hold = () => !!tween || performance.now() - awake < 700 || cur.explode !== S.explode      // 第一次畫最慢，先在載入畫面後面畫好
  if (deep.build) { S.level = 'ship'; startBuild(deep.code, deep.T) } else if (deep.bp) openBp(deep.code, deep.part); else if (deep.mat != null) { layout(); openMat(deep.mat) } else go(deep.level ? deep : { level: 'ship' }, { dur: 2.6 }).then(() => { if (deep.play && partInfo(deep.code, deep.part)) playGo(`${deep.code}.${deep.part}.${deep.play}`) }); requestAnimationFrame(loop)
  try { await stage.compile() } catch { }
  $('#load').classList.add('off'); setTimeout(() => $('#load').remove(), 900)
  if (S.level === 'ship' && !build.on && !S.bp) idle()
}
/** 外觀看得到之後，背景把內部也載好 */
async function idle(force) { if (innerWidth <= 820 && !force) return; for (const i of IDS) if (models[i]) { await models[i].load(['ext', 'int']); slosh.add(models[i]); await prep(models[i], stage, mats, (navigator.deviceMemory ?? 8) >= 8 && innerWidth > 1000, true); await new Promise(r => setTimeout(r, 120)) } }
async function need(o, groups, what) {
  const tot = o.size(groups); if (!tot) return o.load(groups); let n = 0; const b = $('#busy'); b.hidden = false; const up = () => { b.firstChild.style.width = `${n / tot * 100}%`; b.lastChild.textContent = `載入${what} ${(n / 1e6).toFixed(1)} / ${(tot / 1e6).toFixed(1)} MB` }; up()
  try { await o.load(groups, k => { n += k; up() }) } finally { b.hidden = true }
}
function parseHash() { const h = decodeURIComponent(location.hash.slice(1)), [c, p, play] = h.split('.'), b = c.match(/^build(?:-([MKNR]\d\d))?$/), g = c.match(/^bp(?:-([A-Z]\d\d))?$/); const mt = c.match(/^mat(?:-([a-z][a-z0-9]?))?$/); if (mt) return { mat: MAT[mt[1]] && bom.all[mt[1]] ? mt[1] : '' }; if (g) return { bp: true, code: man[g[1]] && INFO[g[1]] ? g[1] : null, part: p }; if (b) return { build: true, code: man[b[1]] && STEPS[b[1]] ? b[1] : null, T: Math.max(0, (+p || 1) - 1) }; return models[c] ? { level: 'module', code: c, part: p, play } : /^[DEFR]/.test(c) && man[c] ? { level: 'detail', code: c, part: p, play } : {} }

// ------------------------------------------------------------ 視角
const viewOf = (code, name) => man[code]?.views.find(v => v.name === name)
const shipView = () => S.mat === '' ? bom.view() : S.cmp ? CFG.cmpView : ({ ...HERO, dist: S.explode > .3 ? HERO.dist * 1.8 : HERO.dist })
const dir = v => { const a = v.az * Math.PI / 180, e = v.el * Math.PI / 180; return new THREE.Vector3(Math.cos(a) * Math.cos(e), Math.sin(e), -Math.sin(a) * Math.cos(e)) }
function pose(v, org = 0) { const t = new THREE.Vector3(v.target[0] + org, v.target[2], -v.target[1]); return { t, d: dir(v), r: stage.dist(v) } }
function place(v, org) { const p = pose(v, org); stage.ctl.target.copy(p.t); stage.cam.position.copy(p.t).addScaledVector(p.d, p.r); stage.ctl.update() }
function fly(p, dur = 1.5) {
  if (reduce) dur = .01; const c = stage.cam, t0 = stage.ctl.target.clone(), o = c.position.clone().sub(t0), r0 = o.length(), s0 = new THREE.Spherical().setFromVector3(o), s1 = new THREE.Spherical().setFromVector3(p.d); let dth = s1.theta - s0.theta; dth = ((dth + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI
  tween = { k: 0, dur, f: k => { const e = k < .5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2; stage.ctl.target.lerpVectors(t0, p.t, e); const r = Math.exp(THREE.MathUtils.lerp(Math.log(r0), Math.log(p.r), e)); c.position.setFromSpherical(new THREE.Spherical(r, THREE.MathUtils.lerp(s0.phi, s1.phi, e), s0.theta + dth * e)).add(stage.ctl.target) } }
}
/** 沿方向 d 自動取景：讓拆開後看得到的零件剛好裝進可視區 */
function fit(d, items, mx, my) {
  const sh = stage.shift, H = Math.tan(stage.cam.fov * Math.PI / 360), tx = H * stage.w / stage.h * (stage.w - sh.x - sh.z) / stage.w * mx, ty = H * (stage.h - sh.y - sh.w) / stage.h * my
  const r = new THREE.Vector3(0, 1, 0).cross(d).normalize(), u = d.clone().cross(r), P = []; for (const [o, e, cut, dx] of items) for (const [x, y, z] of o.points(e, cut, dx)) P.push([x * r.x + y * r.y + z * r.z, x * u.x + y * u.y + z * u.z, x * d.x + y * d.y + z * d.z])
  if (!P.length) return null; const z0 = P.reduce((s, p) => s + p[2], 0) / P.length; let cx = 0, cy = 0, R = 0
  for (let k = 0; k < 6; k++) { R = 0; for (const p of P) R = Math.max(R, p[2] - z0 + Math.max(Math.abs(p[0] - cx) / tx, Math.abs(p[1] - cy) / ty)); let a = 1e9, b = -1e9, c = 1e9, e = -1e9; for (const p of P) { const w = R - p[2] + z0; a = Math.min(a, (p[0] - cx) / w); b = Math.max(b, (p[0] - cx) / w); c = Math.min(c, (p[1] - cy) / w); e = Math.max(e, (p[1] - cy) / w) } cx += (a + b) / 2 * R; cy += (c + e) / 2 * R }
  return { t: r.multiplyScalar(cx).addScaledVector(u, cy).addScaledVector(d, z0), d, r: R }
}
const inner = e => Math.max(0, (e - .45) / .55) * .8
function fitNow(d) {
  if (S.level === 'ship') return fit(d, IDS.filter(i => i !== AX && models[i]?.ready).map(i => [models[i], models[i].loaded.int ? inner(S.explode) : 0, S.cut, models[i].x0 + spread(i, S.explode)]), .93, .72)
  const o = models[S.code]; return o?.ready ? fit(d, [[o, S.explode, S.cut, o.x0]], S.explode > .35 ? .7 : S.level === 'detail' ? .72 : .8, .92) : null
}
function defaultView() {
  const c = S.code, e = S.explode > .35, x = e && viewOf(c, 'ex')
  if (S.level === 'ship') return (e && !S.cmp && S.mat == null && fitNow(dir(HERO))) || pose(shipView())
  const v = x || (S.cut && viewOf(c, 'cut')) || viewOf(c, 'hero') || { target: [0, 0, 0], dist: 100, az: -60, el: 20, fov: 34 }, f = fitNow(dir(v)); if (f) return f
  return pose(S.level === 'detail' ? { ...v, dist: v.dist * 1.18 } : { ...v, dist: v.dist * 1.07 }, S.level === 'module' ? models[c].x0 : 0)
}

// ------------------------------------------------------------ 狀態切換
async function go(n, { dur = 1.6, keep = false } = {}) {
  if (build.on) quitBuild(); offMat(); if (n.level !== S.level || n.code !== S.code || n.part !== layers.part) lay.off()
  const prev = { ...S }, chg = n.level !== S.level || n.code !== S.code
  if (n.level !== 'ship' && !man[n.code]) return
  Object.assign(S, { level: n.level, code: n.code ?? null, part: n.part || null }); if (chg) { S.cmp = false; if (S.ruler) toggleRuler(false); S.flow = null; flows.set(null); S.explode = 0; S.cut = n.level !== 'ship' }
  put(); ui(); layout()
  if (n.level !== 'ship') { const o = n.level === 'detail' ? detail(n.code) : models[n.code]; const g = n.level === 'detail' ? ['all'] : ['ext', 'int'], rdy = () => !o.size(g) && o.objs.length && o.prepped === o.objs.length && o.texed === o.objs.length; o.wait = !rdy(); try { await need(o, n.level === 'detail' ? ['all'] : ['ext', 'int'], n.level === 'detail' ? '特寫' : '內部'); slosh.add(o); o.wait = !rdy(); if (o.wait) { const b = $('#busy'); b.hidden = false; b.firstChild.style.width = '100%'; b.lastChild.textContent = '正在準備畫面'; try { await prep(o, stage, mats) } finally { b.hidden = true } } } finally { o.wait = false } }
  if (S.level !== n.level || S.code !== (n.code ?? null)) return
  bar()
  if (chg) { arrange(prev); fly(defaultView(), prev.level === 'detail' || n.level === 'detail' ? .01 : dur); if (n.level === 'detail') { const p = defaultView(); stage.cam.position.copy(p.t).addScaledVector(p.d, p.r * 1.5); fly(p, 1.4) } }
  if (S.part && !keep) reveal(S.part)
  if (S.level === 'ship') idle()
}
const put = () => history.replaceState(null, '', S.level === 'ship' ? location.pathname + location.search : `#${S.code}${S.part ? '.' + S.part : ''}${layers?.on ? '.take' : ''}`)
/** k = 代號.零件.take（原地一層一層打開）或 flow（拿起來玩） */
async function playGo(k) {
  if (!k) return bench.close(); const [c, p, m] = k.split('.'), lv = /^[DEFR]/.test(c) ? 'detail' : 'module'; if (bench.on && (S.code !== c || m === 'take')) { bench.close(true); layout(); lights() }
  if (S.level !== lv || S.code !== c) await go({ level: lv, code: c, part: p }, { keep: true }); if (S.code !== c) return; if (S.part !== p) { lay.off(); S.part = p } setHover(null); S.mouse = null; if (m === 'take' || !bench.open(models[c], p)) { ui(); layout(); return void lay.run('open') } lay.off(); layout(); history.replaceState(null, '', `#${c}.${p}.flow`)
}
/** 特寫模型：第一次用到才建立 */
function detail(code) { const o = models[code] ??= Object.assign(new Model(code, man[code], mats, BASE), { x0: 0, detail: true }); if (!o.root.parent) { o.root.visible = false; stage.scene.add(o.root); stage.pickScene.add(o.proxy) } return o }
/** 進入艙段時，其他艙段沿船軸滑開 */
let slide = { f: 0, to: 0, i: -1 }
function arrange() {
  const det = S.level === 'detail'; for (const [c, o] of Object.entries(models)) if (o.detail) o.root.visible = det && c === S.code
  slide.to = S.level === 'module' ? 1 : 0; if (S.level === 'module') { const i = IDS.indexOf(S.code); if (slide.i !== i && slide.f > .5) slide.f = .5; slide.i = i } if (det) slide.f = 1
  lights(); stage.scene.environmentIntensity = det ? 1.15 : .85; stage.key.intensity = det ? 3 : 3.4
  const R = S.level === 'ship' ? 330 : det ? radius(models[S.code]) * 1.35 : Math.max(POS[S.code].len, POS[S.code].r * 2) * .95; stage.frameLight(new THREE.Vector3(S.level === 'module' ? models[S.code].x0 : 0, 0, 0), R)
}
/** 全船剖面時，把四盞燈借給兩個大艙筒 */
const DRUM = CFG.drums
function lights() { if (build.on) { const l = build.lights(); stage.setLights(l?.[0], new THREE.Vector3(l?.[1] ?? 0, 0, 0), l?.[2]); return } const m = S.level === 'ship' ? null : man[S.code]; stage.setLights(m ? m.lights : S.cut ? DRUM : null, new THREE.Vector3(S.level === 'module' ? models[S.code].x0 : 0, 0, 0), TUNE[S.code]?.light ?? 1) }
function radius(o) { if (o._r) return o._r; const b = new THREE.Box3(); for (const q of o.objs) for (const m of q.meshes) { m.updateWorldMatrix(true, false); if (m.isInstancedMesh) { const s = m.boundingSphere.clone().applyMatrix4(m.matrixWorld); b.expandByPoint(s.center) } else { m.geometry.computeBoundingBox(); b.union(m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld)) } } return o._r = b.getSize(new THREE.Vector3()).length() / 2 }
/** 藏在裡面、或被剖面拿掉的零件，先讓它看得到 */
function expose(id) {
  const P = models[S.code]?.parts.get(id); if (!P) return
  if (S.level === 'module' && !S.cut && S.explode < .2 && !P.objs.some(q => q.ext)) { S.cut = true; ui() }
  if (S.level === 'module' && S.cut && P.objs.length && P.objs.every(q => q.cut)) { S.cut = false; ui() }
}
/** 打開零件時的視角：方向不變，但至少從斜上方看，才看得進去 */
function layPose() { const d = stage.cam.position.clone().sub(stage.ctl.target).normalize(); if (layers.ax === 1 && d.y < .34) { d.y = 0; d.normalize().multiplyScalar(.94); d.y = .34 } return fit(d, [[layers, 0, 0, models[S.code].x0]], .8, .9) }
/** 從清單點零件：藏在裡面的自動切開，再把鏡頭帶過去 */
function reveal(id) {
  const o = models[S.code], P = o?.parts.get(id); if (!P) return
  expose(id)
  const b = new THREE.Box3(), t = new THREE.Box3(); o.root.updateMatrixWorld(true); let one = null; for (const q of P.objs) { if (S.cut && q.cut) continue; const u = new THREE.Box3(); for (const m of q.meshes) { if (m.isInstancedMesh) { m.computeBoundingBox(); t.copy(m.boundingBox) } else { m.geometry.computeBoundingBox(); t.copy(m.geometry.boundingBox) } u.union(t.applyMatrix4(m.matrixWorld)) } b.union(u); if (innerWidth <= 820 && P.objs.length > 1 && !one && !u.isEmpty()) one = u /* 手機畫面窄，分散的零件只對準第一個 */ } if (b.isEmpty()) return
  const c = b.getCenter(new THREE.Vector3()); let r = b.getSize(new THREE.Vector3()).length() / 2; const dv = defaultView(), a = o.anchor(id, new THREE.Vector3()); if (a && r > dv.r * .12) { c.lerp(a, .35) }
  const w = one ? one.getSize(new THREE.Vector3()).length() / 2 : r; if (r > w * 1.8) { one.getCenter(c); r = w }
  const free = 1 - (stage.shift.x + stage.shift.z) / stage.w; fly({ t: c, d: stage.cam.position.clone().sub(stage.ctl.target).normalize(), r: THREE.MathUtils.clamp(r * 3.6 / Math.sqrt(free), dv.r * .16, dv.r * 1.05) }, 1.2)
}
async function compare() { if (S.mat != null) { offMat(); history.replaceState(null, '', location.pathname + location.search) } if (S.ruler) toggleRuler(false); S.cmp = !S.cmp; if (S.cmp) { S.flow = null; flows.set(null); S.explode = 0; S.cut = false; await need(models[XC], ['ext'], '比例參考'); await prep(models[XC], stage, mats) } ui(); fly(defaultView(), 2.2) }
/** 比例尺：2D 對數縮放，蓋在 3D 畫面上 */
let ruler = null
function toggleRuler(on) { if (on) offMat(); ruler ??= new Ruler($('#ruler'), CFG.key, () => { if (S.ruler) ui() }); S.ruler = on; document.body.classList.toggle('rul', on); if (on) ruler.open(); ui(); layout() }
/** 材料：null = 關著、'' = 所有材料、代號 = 其中一種。方塊放在船旁邊，選了一種就讓用得多的艙段亮起來 */
function offMat() { if (S.mat == null) return; S.mat = null; bom.group.visible = false; document.body.classList.remove('mtl'); stage.sd = 3; stage.shadowDirty = 2 }
async function openMat(k = '') {
  if (k === '-') { offMat(); history.replaceState(null, '', location.pathname + location.search); ui(); layout(); return fly(defaultView(), 1.6) }
  if (S.bp) closeBp(); if (S.level !== 'ship' || build.on) { const p = go({ level: 'ship' }); await p } if (S.ruler) toggleRuler(false); S.cmp = false; if (S.flow) { S.flow = null; flows.set(null) } S.explode = 0; S.cut = false; setHover(null)
  S.mat = k; bom.group.visible = true; document.body.classList.add('mtl'); stage.sd = 3; stage.shadowDirty = 2; history.replaceState(null, '', `${location.pathname + location.search}#mat${k ? '-' + k : ''}`)
  for (const g of document.querySelectorAll('#strip g[data-mod]')) g.style.setProperty('--q', k ? Math.sqrt(bom.share(g.dataset.mod, k)).toFixed(2) : 0); ui(); layout(); fly(defaultView(), 1.8)
}
/** 藍圖：同一批模型換成線稿來畫，有自己的圖紙和縮放 */
let bp = null
function openBp(code = null, part = null) {
  lay.off(); offMat(); if (build.on) quitBuild(); if (S.ruler) toggleRuler(false); bp ??= new Blueprint($('#bp'), { stage, models, man, INFO, IDS, need, make: detail, reduce, cb: k => { if (bp.code == null) { if (k) openBp(k) } else { bp.select(k === bp.part ? null : k); bpUi() } } })
  if (!$('#bps').options.length) { const G = { ship: '總圖', module: '艙段', detail: '細部', bot: '施工機器' }, g = {}; for (const c of bp.list) (g[isBot(c) ? 'bot' : bp.kind(c)] ??= []).push(c); $('#bps').innerHTML = Object.entries(g).map(([k, L]) => `<optgroup label="${G[k]}">${L.map(c => `<option value="${c ?? ''}">${bp.no(c)}　${esc(bp.title(c))}</option>`).join('')}</optgroup>`).join('') }
  for (const o of Object.values(models)) o.snap(); Model.soft = false; S.bp = bp.on = true; S.mouse = null; tween = null; S.cmp = false; if (models[XC]) models[XC].root.visible = false; S.flow = null; flows.set(null); setHover(null); document.body.classList.add('bpm'); document.body.classList.remove('light'); bp.open(code && INFO[code] ? code : null, part && partInfo(code, part) ? part : null); bpUi()
}
/** 回到 3D，停在藍圖正在看的那個部位 */
function closeBp() {
  const code = bp.code, part = bp.part; S.bp = bp.on = false; Model.soft = !reduce; for (const o of Object.values(models)) o.snap(); bp.tk++; document.body.classList.remove('bpm'); $('#tip').hidden = true; for (const o of Object.values(models)) { o.explode = -1; o.cut = null; o.angle = NaN; o.moveTo(o.x0) } stage.sd = 3; stage.shadowDirty = 2
  const lv = bp.kind(code); S.explode = cur.explode = 0; if (lv === 'ship') S.cut = false; layout(); const same = S.level === lv && S.code === code; go({ level: lv, code, part }).then(() => { if (same && !part) { arrange(); fly(defaultView(), .01) } })
}
const sheetStep = d => { const L = bp.list; openBp(L[(L.indexOf(bp.code) + d + L.length) % L.length]) }
function bpUi() { history.replaceState(null, '', `${location.pathname + location.search}#bp${bp.code ? '-' + bp.code : ''}${bp.part ? '.' + bp.part : ''}`); $('#bps').value = bp.code ?? ''; ui() }
function bpCrumb() { const I = INFO[bp.code]; $('#crumb').innerHTML = I ? `<button data-sheet="">總圖</button><em>›</em>${I.host ? `<button data-sheet="${I.host}">${esc(INFO[I.host].name)}</button><em>›</em>` : ''}<button data-bpart="">${esc(I.name)}</button>` : '' }
function bpPanel() {
  const c = bp.code, I = INFO[c], row = (L, t) => L.length ? `<h3>${t} <small>${L.length} 張</small></h3><ol class="pl">${L.map(k => `<li><button data-sheet="${k}"><i>${+k.slice(1)}</i><b>${esc(INFO[k].name)}</b><span>${bp.no(k)}</span></button></li>`).join('')}</ol>` : '', back = '<button class="back" data-bp="">‹ 回到 3D</button>'
  if (c == null) return `${back}<h2>${CFG.name}藍圖</h2><p>整套圖紙共 ${bp.list.length} 張，線條都從同一份 3D 模型畫出來。點艙段就會打開它的分圖。</p><ul class="how"><li><b>縮放</b><span>滾輪或兩指，放多大線條都清楚</span></li><li><b>移動</b><span>按住拖動</span></li><li><b>點兩下</b><span>把那一張視圖放到最大</span></li></ul>${row(bp.list.filter(k => k && bp.kind(k) === 'module'), '艙段分圖')}${row(bp.list.filter(k => k && bp.kind(k) === 'detail' && !isBot(k)), '細部圖')}${row(BOTS, '施工機器')}`
  if (bp.part) { const p = partInfo(c, bp.part), k = partNo(c, bp.part), n = I.parts.length, a = I.parts[(k - 2 + n) % n], b = I.parts[k % n]; return `<button class="back" data-bpart="">‹ ${esc(I.name)}圖面</button><h2>${esc(p.name)}</h2><div class="role">${esc(p.role)}</div><p>${esc(p.desc)}</p>${stats(p.specs)}<button class="how2 lay" data-bp=""><b>在 3D 裡看</b><span>回到立體模型，直接停在這個零件</span></button><div class="nav"><button data-bpart="${esc(a.id)}">上一個<br><b>${esc(a.name)}</b></button><button data-bpart="${esc(b.id)}">下一個<br><b>${esc(b.name)}</b></button></div>` }
  const d = detOf(c), host = bp.kind(c) === 'detail' ? I.host : null
  return `${back}<h2>${esc(I.name)}</h2><p class="tag">${esc(I.tagline)}</p>${stats(I.stats)}${d ? `<button class="how2 lay" data-sheet="${d.id}"><b>細部圖：${esc(d.name)}</b><span>${bp.no(d.id)}　${esc(d.scale ?? '')}</span></button>` : ''}${host ? `<button class="how2 lay" data-sheet="${host}"><b>所在艙段：${esc(INFO[host].name)}</b><span>${bp.no(host)}</span></button>` : ''}<h3>零件 <small>${I.parts.length} 項，點一下在圖上標出來</small></h3><ol class="pl">${I.parts.map((p, i) => `<li><button data-bpart="${esc(p.id)}"><i>${i + 1}</i><b>${esc(p.name)}</b><span>${esc(p.role)}</span></button></li>`).join('')}</ol>`
}
function setExplode(v, user) { if (layers.on) { lay.off(); put(); ui() } const was = S.explode; S.explode = v; $('#exr').value = v; if (was < .35 !== v < .35) fly(defaultView(), 1.6); if (v > .02 && S.level === 'ship') idle(true); if (!user) ui(); bar() }

// ------------------------------------------------------------ 介面
function layout() { const m = innerWidth <= 820, pw = m ? 0 : $('#panel').offsetWidth; stage.setFree(m ? 0 : 0, 60, pw, m ? innerHeight * .42 + 60 : $('#tools').offsetHeight + 6) }
function bar() { document.body.classList.toggle('bld', build.on); $('#btl').hidden = !build.on; $('#bar').hidden = build.on; $('#matb').setAttribute('aria-pressed', S.mat != null); $('#how').hidden = S.level === 'detail' && !STEPS[S.code]; if (build.on) buildBar(); $('#exr').style.setProperty('--v', `${S.explode * 100}%`); $('#exo').textContent = `${Math.round(S.explode * 100)}%`; $('#cut').setAttribute('aria-pressed', S.cut); $('#spin').setAttribute('aria-pressed', S.spin); $('#lab').setAttribute('aria-pressed', S.labels); const pp = S.level === 'detail' ? S.paper.detail : S.paper.space; $('#bg').setAttribute('aria-pressed', pp); document.body.classList.toggle('light', pp && !S.bp); $('#cmp').hidden = S.level !== 'ship' || !models[XC]; $('#cmp').setAttribute('aria-pressed', S.cmp); $('#spin').hidden = S.cut || S.explode > .01 || !CFG.spins.length || !(S.level === 'ship' || CFG.spins.includes(S.code)); { const o = models[S.code]; $('#cut').hidden = S.level === 'detail' && !!o?.ready && !o.objs.some(q => q.cut) } }
const stats = a => a?.length ? `<div class="st">${a.map(([k, v]) => `<div><b${[...String(v)].reduce((n, c) => n + (c > '\u2e80' ? 1 : .56), 0) > 7.2 ? ' class="s"' : ''}>${esc(v)}</b><span>${esc(k)}</span></div>`).join('')}</div>` : ''
const plist = code => `<ol class="pl">${INFO[code].parts.map((p, i) => `<li><button data-part="${esc(p.id)}" class="${p.id === S.part ? 'on' : ''}"><i>${i + 1}</i><b>${esc(p.name)}</b><span>${esc(p.role)}</span></button></li>`).join('')}</ol>`
const isBot = c => /^R/.test(c ?? ''), detOf = code => Object.values(INFO).find(d => d.host === code && man[d.id] && !isBot(d.id)), botsOf = (code, part) => INFO[BOTS[0]]?.host === code && (!part || /robot|hive|seed|printer/.test(part)) ? (part === 'seed' ? [BOTS[0]] : BOTS) : []
const botGrid = (list, t, d) => list?.length ? `<h3>${t}${d ? ` <small>${d}</small>` : ''}</h3><div class="bots">${list.map(c => `<button data-det="${c}" class="${c === S.code ? 'on' : ''}"><img src="${BASE}thumbs/${c}.jpg" alt="" loading="lazy"><b>${esc(INFO[c].name)}</b><span>${esc(INFO[c].stats[0][1])}</span></button>`).join('')}</div>` : ''
const detCard = d => d ? `<button class="det" data-det="${d.id}"><img src="${BASE}thumbs/${d.id}.jpg" alt="" loading="lazy" onerror="this.remove()"><div><b>放大看：${esc(d.name)}</b><span>${esc(d.scale ?? '')}${d.human === false ? '' : '，有真人比例'}</span></div></button>` : ''
function ui() {
  if (bench?.on) { const P = $('#panel'), h = bench.panel(), b = bench.key; if (P.dataset.k !== h) { const y = P.dataset.b === b ? P.scrollTop : 0; P.innerHTML = h; P.scrollTop = y; P.dataset.k = h; P.dataset.b = b } return }
  $('#exr').value = S.explode; bar(); const P = $('#panel'), I = INFO[S.code]; let h = ''
  const live = IDS.filter(i => models[i] && INFO[i])
  if (S.bp) h = bpPanel()
  else if (S.mat != null) h = bom.panel(S.mat)
  else if (build.on) h = buildPanel(I)
  else if (S.level === 'ship') {
    if (S.flow) { const f = FLOWS.find(f => f.id === S.flow); h = `<button class="back" data-flow="">‹ 全船總覽</button><h2>${f.name}怎麼走</h2><p>${esc(f.text)}</p><h3>經過的艙段</h3><ol class="steps">${f.steps.map(([m, t]) => `<li><button data-mod="${m}"><b>${esc(INFO[m]?.name ?? m)}</b><span>${esc(t)}</span></button></li>`).join('')}</ol>` }
    else if (S.cmp) h = S.ruler ? ruler.panel() : `<button class="back" data-cmp>‹ 全船總覽</button><h2>${CFG.cmpH2}</h2><p>${CFG.cmpP}</p><button class="how2" data-ruler><b>拉一條比例尺</b><span>從台北 101 一路放大到銀河系，三艘船都在上面</span></button>${INFO[XC].parts.map(p => `<h3>${esc(p.name)} <small>${esc(p.role)}</small></h3><p>${esc(p.desc)}</p>`).join('')}${CFG.cmpEnd}`
    else h = `<h2>${CFG.h2}</h2><p>${CFG.intro}</p>
      <ul class="how">${HOWTO}</ul>
      ${howCard(null, '看它怎麼蓋起來', CFG.how)}<button class="how2 lay" data-bp=""><b>看藍圖</b><span>三視圖、剖面、尺寸和零件編號，可以一直放大</span></button><button class="how2 lay" data-mat=""><b>看要用哪些材料</b><span>${bom.list.length} 種材料、從哪裡來、怎麼做、每一步用掉多少</span></button><button class="how2 lay" data-ship="energy" data-at="${{ changdu: 'fusion', beiming: 'hole', tunan: 'neutron' }[CFG.key]}"><b>這種能源怎麼來的</b><span>從化學火箭到中子星，九代能源的演變</span></button>${CFG.layers ? `<button class="how2 lay" data-mod="${AX}"><b>${CFG.layers[0]}</b><span>${CFG.layers[1]}</span></button>` : ''}${CFG.botsCard ? `<button class="how2 lay" data-det="${BOTS[0]}"><b>${CFG.botsCard[0]}</b><span>${CFG.botsCard[1]}</span></button>` : ''}
      ${stats(CFG.stats)}
      <p style="font-size:14px;color:var(--mut)">${CFG.note}</p>
      <h3>艙段 <small>由船頭到船尾</small></h3><ol class="pl">${live.map(i => `<li><button data-mod="${i}"><i>${IDS.indexOf(i) + 1}</i><b>${esc(INFO[i].name)}</b><span>${esc(INFO[i].tagline)}</span></button></li>`).join('')}</ol>
      ${playList(bench?.codes ?? [], c => INFO[c].name)}${botGrid(BOTS, `${BOTS.length} 種施工機器`, '點進去看用什麼做、怎麼做')}
      <h3>另外兩艘船</h3>${OTHERS.map(o => `<button class="det" data-ship="${o.key}"><img src="${BASE}thumbs/${o.key}.jpg" alt="" loading="lazy" onerror="this.remove()"><div><b>${o.name}　${o.size}</b><span>${o.card}</span></div></button>`).join('')}`
  } else if (S.part && partInfo(S.code, S.part)) {
    const p = partInfo(S.code, S.part), k = partNo(S.code, S.part), n = I.parts.length, a = I.parts[(k - 2 + n) % n], b = I.parts[k % n]
    h = `<button class="back" data-part="">‹ ${esc(I.name)}</button><h2>${esc(p.name)}</h2><div class="role">${esc(p.role)}</div>${lay.card()}<p>${esc(p.desc)}</p>${playCard(S.code, S.part)}${stats(p.specs)}<div class="nav"><button data-part="${esc(a.id)}">上一個<br><b>${esc(a.name)}</b></button><button data-part="${esc(b.id)}">下一個<br><b>${esc(b.name)}</b></button></div>${S.level === 'module' ? detCard(detOf(S.code)) + botGrid(botsOf(S.code, S.part), '點進去看機器') : ''}`
  } else {
    const L = live, i = L.indexOf(S.code), a = L[(i - 1 + L.length) % L.length], b = L[(i + 1) % L.length]
    h = `${S.level === 'detail' ? isBot(S.code) && S.bT != null ? '<button class="back" data-bmod="">‹ 回到全船建造</button>' : `<button class="back" data-mod="${I.host}">‹ 回到${esc(INFO[I.host]?.name)}</button>` : ''}<h2>${esc(I.name)}</h2><p class="tag">${esc(I.tagline)}</p><p>${esc(I.summary)}</p>${stats(I.stats)}${S.level === 'module' ? detCard(detOf(S.code)) + howCard(S.code, '看這一段怎麼組裝', `${STEPS[S.code].length} 個步驟，從第一根骨架到完工`) : isBot(S.code) ? howCard(S.code, `看${I.name}怎麼做出來`, `${STEPS[S.code].length} 個步驟，一件一件裝上去`) : ''}${S.level === 'module' ? botGrid(botsOf(S.code), '住在這裡的施工機器') : ''}${playList([S.code], () => '點開來玩')}${bom.sum(S.code)}<h3>零件 <small>${isBot(S.code) ? `${I.parts.length} 項，點開看用什麼做` : `${I.parts.length} 項，由外到內`}</small></h3>${plist(S.code)}${isBot(S.code) ? botGrid(BOTS, '其他施工機器') : ''}${S.level === 'module' ? `<div class="nav"><button data-mod="${a}">上一段<br><b>${esc(INFO[a].name)}</b></button><button data-mod="${b}">下一段<br><b>${esc(INFO[b].name)}</b></button></div>` : ''}`
  }
  const key = [S.level, S.code, S.part, S.flow, S.cmp, S.ruler && 'r' + ruler.i, build.on && 'b' + build.idx, S.bp && 'p' + bp.code + bp.part, S.mat != null && 'm' + S.mat, S.part && lay?.key].join(); if (P.dataset.k !== key) { const y = S.ruler && /r\d+,/.test(P.dataset.k) ? P.scrollTop : 0; P.innerHTML = h; P.scrollTop = y; P.dataset.k = key; if (S.ruler) { const e = P.querySelector('.pl .on'); if (e) { const a = e.getBoundingClientRect(), q = P.getBoundingClientRect(); if (a.bottom > q.bottom - 8) P.scrollTop += a.bottom - q.bottom + 60; else if (y && a.top < q.top + 8) P.scrollTop -= q.top - a.top + 60 } } }
  if (S.bp) return bpCrumb()
  const host = S.level === 'detail' ? I.host : S.level === 'module' ? S.code : null
  $('#crumb').innerHTML = host ? `<button data-home>全船</button><em>›</em><button data-mod="${host}">${esc(INFO[host]?.name)}</button>${S.level === 'detail' ? `<em>›</em><button data-part="">${esc(I.name)}</button>` : ''}` : ''
  for (const g of document.querySelectorAll('#strip g[data-mod]')) g.classList.toggle('on', g.dataset.mod === host)
  $('#flows').hidden = S.level !== 'ship' || S.cmp || build.on; for (const b of document.querySelectorAll('#flows button')) b.setAttribute('aria-pressed', b.dataset.flow === S.flow); $('#tip').hidden = true; buildLabels()
}
function buildStrip() {
  const g = MODULES.filter(m => man[m.id]).sort((a, b) => (b.id === AX) - (a.id === AX)).map(m => `<g data-mod="${m.id}" tabindex="0" role="button" aria-label="${esc(INFO[m.id]?.name)}"><path transform="translate(${250 + m.x} 20) scale(1 ${CFG.strip})" d="${SIL[m.id]}"/>${m.id !== AX ? `<rect class="hit" x="${250 + m.x - m.len / 2}" y="0" width="${m.len}" height="42"/>` : ''}</g>`).join('')
  let t = ''; for (const [x, l] of CFG.ticks) t += `<line x1="${x}" x2="${x}" y1="42" y2="${l ? 45.5 : 44}"/>${l ? `<text x="${x}" y="52">${l}</text>` : ''}`
  $('#strip').innerHTML = `<svg viewBox="-8 0 516 54" preserveAspectRatio="xMidYMid meet"><line x1="0" x2="500" y1="42" y2="42"/>${t}${g}</svg>`
}
function buildFlows() { $('#flows').innerHTML = `<span>看系統怎麼流動</span>${FLOWS.map(f => `<button data-flow="${f.id}" aria-pressed="false" style="--c:${f.color}">${f.name}</button>`).join('')}` }

// ------------------------------------------------------------ 標籤 (兩側引線)
let labs = []; const v3 = new THREE.Vector3()
function buildLabels() {
  const L = $('#labels'), I = INFO[S.code]; labs = []; const add = (id, no, name, get, cls = '') => labs.push({ id, no, name, get, cls })
  if (build.on) { if (build.code) { const c = S.code; for (const q of build.stageNow.p) { const id = q.split(':')[0]; if (['spine', 'collar'].includes(id)) continue; const p = partInfo(c, id); if (p) add(id, partNo(c, id), p.name, o => models[c].ready && build.P?.some(g => g.step === build.idx && !g.skin && g.p > .12) && !!models[c].anchor(id, o) && (models[c].cut || models[c].anchors[id].ext)) } } else for (const [k, t, u] of build.stageNow.tags) add(k, '', t, o => build.tag(k, o, u), tagGo(k) ? '' : 'inert') }
  else if (S.cmp) { for (const p of INFO[XC].parts) add(p.id, '', CFG.cmpShort?.includes(p.id) || innerWidth <= 820 ? p.name : `${p.name}　${p.role}`, o => models[XC].ready && !!models[XC].anchor(p.id, o), 'near'); if (CFG.cmpSelf) add('_self', '', CFG.cmpSelf, o => (o.set(110, 28, 12), true), 'near') }
  if (S.mat != null) { const few = innerWidth <= 820, L = S.mat ? [S.mat] : [...bom.list, ...bom.fuel].filter(k => bom.cubes[k]).sort((a, b) => bom.side(b) - bom.side(a)).slice(0, few ? 5 : 99); for (const k of L) add('mat:' + k, '', `${MAT[k].n}　${bom.f(bom.all[k])}`, o => bom.anchor(k, o), 'near'); if (S.mat) for (const m of MODULES) { const v = bom.use[m.id]?.[S.mat]; if (m.id !== AX && models[m.id] && v / bom.all[S.mat] > .01) add(m.id, '', `${INFO[m.id].name}　${bom.f(v)}`, o => { o.set(models[m.id].root.position.x, m.r * .8, m.r * .3); return true }) } }
  else if (build.on) { } else if (S.level === 'ship') for (const m of MODULES) { if (S.cmp && !CFG.cmpLab.includes(m.id)) continue; if (!models[m.id] || !INFO[m.id]) continue; if (m.id === AX) continue; add(m.id, IDS.indexOf(m.id) + 1, INFO[m.id].name, o => { const q = models[m.id]; o.set(q.root.position.x, m.r * .8, m.r * .3); return true }) }
  else if (I) {
    I.parts.forEach((p, i) => { const c = S.code; if (['spine', 'collar'].includes(p.id) && S.part !== p.id) return; add(p.id, i + 1, p.name, o => { const q = models[c]; if (!q?.ready) return false; const a = q.anchor(p.id, o); if (!a) return false; return S.part === p.id || S.cut || cur.explode > .12 || S.level === 'detail' || q.anchors[p.id].ext }) })
    const d = S.level === 'module' && detOf(S.code); if (d) add('_det', '', `放大看：${d.name}`, o => { o.set(d.at[0] + models[S.code].x0, d.at[2], -d.at[1]); return models[S.code]?.ready && cur.explode < .12 }, 'zoom')
  }
  L.innerHTML = labs.map((l, i) => `<button class="lb ${l.cls} ${l.id === S.part ? 'on' : ''}" data-l="${i}" style="visibility:hidden">${l.no ? `<i>${l.no}</i>` : ''}<span>${esc(l.name)}</span></button>`).join(''); $('#lines').innerHTML = labs.map(l => `<polyline class="${l.id === S.part ? 'on' : ''}"/><circle r="2.5" class="${l.id === S.part ? 'on' : ''}"/>`).join('')
  labs.forEach((l, i) => { l.el = L.children[i]; l.ln = $('#lines').children[i * 2]; l.pt = $('#lines').children[i * 2 + 1]; l.w = l.el.offsetWidth; l.y = null })
}
function drawLabels() {
  const W = stage.w - stage.shift.z, T = stage.shift.y + 14, B = stage.h - stage.shift.w - 26, on = S.labels && !(S.level === 'ship' && S.flow && 0), phone = innerWidth <= 820, vis = []
  for (const l of labs) {
    let ok = on && l.get(v3); if (ok && phone && l.id !== S.part && l.id !== '_det' && l.cls !== 'near') ok = false; if (ok) { v3.project(stage.cam); l.x = (v3.x * .5 + .5) * stage.w; l.py = (-v3.y * .5 + .5) * stage.h; ok = v3.z < 1 && l.x > 8 && l.x < W - 8 && l.py > 40 && l.py < stage.h - stage.shift.w }
    l.el.style.visibility = l.ln.style.visibility = l.pt.style.visibility = ok ? '' : 'hidden'; if (ok) vis.push(l)
  }
  if (build.on && !build.code) { for (const l of vis) { l.tx = clampN(l.x - l.w / 2, 10, W - l.w - 10); l.ty = l.py - 74 < T + 34 ? l.py + 46 : l.py - 74 } vis.sort((a, b) => a.x - b.x); for (let i = 1; i < vis.length; i++) for (let j = 0; j < i; j++) if (vis[i].tx < vis[j].tx + vis[j].w + 8 && Math.abs(vis[i].ty - vis[j].ty) < 28) vis[i].ty = vis[j].ty - 30; for (const l of vis) putLb(l, l.x, l.py, clampN(l.x, l.tx + 8, l.tx + l.w - 8), l.ty > l.py ? l.ty + 2 : l.ty + 26, true); return }
  if (S.level === 'ship' || phone) {      // 全船：上方兩排
    vis.sort((a, b) => a.x - b.x); const rows = []; const top = Math.max(T + 20, Math.min(...vis.filter(l => l.cls !== 'near').map(l => l.py), 900) - 150)
    for (const l of vis) { if (l.cls === 'near') { l.tx = Math.max(10, Math.min(W - l.w - 14, l.x - 12)); l.ty = l.py - 62; for (let k = 0; k < 8; k++) { const o = vis.find(q => q !== l && q.cls === 'near' && q.pl === fr && Math.abs(q.ty - l.ty) < 27 && l.tx < q.tx + q.w + 8 && q.tx < l.tx + l.w + 8); if (!o) break; l.ty = o.ty - 28 } l.pl = fr; putLb(l, l.x, l.py, l.tx + 11, l.ty + 24, true); continue } let r = 0, x = Math.min(W - l.w - 10, Math.max(10, l.x - 12)); while (rows[r] !== undefined && x < rows[r] + 14) r++; rows[r] = x + l.w; l.tx = x; l.ty = top + r * 29; putLb(l, l.x, l.py, l.tx + 11, l.ty + 24, true) } return
  }
  const cx = vis.reduce((s, l) => s + l.x, 0) / (vis.length || 1), side = [[], []]; vis.sort((a, b) => a.x - b.x).forEach((l, i) => side[i < vis.length / 2 ? 0 : 1].push(l))
  side.forEach((a, s) => { a.sort((p, q) => p.py - q.py); const h = 32, n = a.length; if (!n) return; let y = a.map(l => l.py); for (let k = 0; k < 24; k++) { for (let i = 1; i < n; i++) { const o = h - (y[i] - y[i - 1]); if (o > 0) { y[i] += o / 2; y[i - 1] -= o / 2 } } y[0] = Math.max(T, y[0]); y[n - 1] = Math.min(B, y[n - 1]) } for (let i = 1; i < n; i++) y[i] = Math.max(y[i], y[i - 1] + h * .82)
    a.forEach((l, i) => { l.tx = s ? W - l.w - 18 : 18; l.ty = y[i] - 14; l.el.classList.toggle('r', !!s); putLb(l, l.x, l.py, s ? l.tx - 6 : l.tx + l.w + 6, y[i]) }) })
}
const clampN = (x, a, b) => Math.min(b, Math.max(a, x))
function putLb(l, x, y, ex, ey, vert) { l.y = l.y == null ? l.ty : l.y + (l.ty - l.y) * .25; const dy = l.y - l.ty; l.el.style.transform = `translate(${l.tx.toFixed(1)}px,${l.y.toFixed(1)}px)`; const kx = vert ? ex : ex + (x > ex ? 1 : -1) * Math.min(26, Math.abs(x - ex) * .5); l.ln.setAttribute('points', vert ? `${ex},${ey + dy} ${ex},${y - Math.sign(y - ey) * Math.min(30, Math.abs(y - ey) * .4)} ${x},${y}` : `${ex},${ey + dy} ${kx},${ey + dy} ${x},${y}`); l.pt.setAttribute('cx', x); l.pt.setAttribute('cy', y) }

// ------------------------------------------------------------ 互動
function hitInfo(P) {      // 點到的零件 → 可前往的目標
  if (!P) return null; const c = P.model.code
  if (c === XC) { const p = partInfo(c, P.part); return { key: '_', name: p.name, sub: p.role, go: null } }
  if (S.level === 'ship') { const m = P.part === 'spine' && models[AX] ? AX : c; return INFO[m] && { key: m, name: INFO[m].name, sub: INFO[m].tagline, go: { level: 'module', code: m } } }
  const p = partInfo(c, P.part); return p && { key: P.part, name: p.name, sub: P.part !== S.part || lay.none === `${c}.${P.part}` ? p.role : layers.on ? layers.k < layers.n - 1 ? '點一下，再開一層' : '點一下，合起來' : '點一下，打開第一層', go: { level: S.level, code: c, part: P.part } }
}
function pickAt(x, y) { for (const o of Object.values(models)) o.syncProxy(); return Model.byId.get(stage.pick(x, y)) }
function act(t) {
  const d = t.dataset; if ('play' in d) return void playGo(d.play); if (d.lay) return void lay.run(d.lay); if (bench?.on) { bench.close(true); layout(); lights() } if ('mat' in d) return void openMat(d.mat); if ('bat' in d) return void startBuild(null, +d.bat); if ('bp' in d) return void (S.bp ? closeBp() : openBp(d.bp || null)); if (S.bp && 'sheet' in d) return void openBp(d.sheet || null); if (S.bp && 'bpart' in d) { bp.select(d.bpart); if (d.bpart) bp.zoomPart(d.bpart); else bp.fit(); return void bpUi() }
  if ('ruler' in d) return void toggleRuler(!S.ruler); if (d.rk) return void ruler.to(+d.rk); if (d.ship === 'energy') return void (location.href = `./energy.html${d.at ? '#' + d.at : ''}`); if (d.ship) return d.ship !== CFG.key && void (location.href = location.pathname + (d.ship === 'changdu' ? '' : `?ship=${d.ship}`) + (S.bp ? '#bp' : ''))
  if ('build' in d) return void startBuild(d.build || null); if ('bexit' in d) return void endBuild(); if (d.bstep) return seekBuild(+d.bstep, true); if ('bmod' in d) return void startBuild(d.bmod || null, d.bmod ? 0 : S.bT ?? 0)
  if (build.on && t.closest?.('#crumb')) { S.bT = null; if (d.mod === build.code || 'part' in d) return void endBuild(); if (d.mod) return void go({ level: 'module', code: d.mod }) }
  if (build.on && d.mod) { if (build.code) startBuild(d.mod); else { const k = d.mod === AX ? CFG.axisStage : STAGES.findIndex(s => s.do?.some(q => q[0] === d.mod)); if (k >= 0) seekBuild(k, true) } return }
  if ('cmp' in d) compare(); else if ('home' in d) { S.bT = null; if (S.cmp) compare(); go({ level: 'ship' }) } else if ('flow' in d) { S.flow = d.flow || null; flows.set(FLOWS.find(f => f.id === S.flow), offsets()); if (S.flow && S.cut) S.cut = false; ui() }
  else if (d.det) openDet(d.det); else if (d.mod) { S.bT = null; go({ level: 'module', code: d.mod }) } else if ('part' in d) { const same = S.part === d.part; S.part = d.part || null; go({ level: S.level, code: S.code, part: S.part }, { keep: same }); if (!S.part) fly(defaultView(), 1.1) }
}
/** 打開特寫或施工機器；從建造過程點進來的，記住剛剛看到哪裡 */
function openDet(code) { if (build.on && !build.code) S.bT = build.T; else if (!(isBot(S.code) && isBot(code))) S.bT = null; go({ level: 'detail', code }) }
const offsets = () => Object.fromEntries(IDS.filter(i => models[i] && i !== AX).map(i => [i, spread(i, S.explode)]))
const spread = (i, e) => { const k = IDS.indexOf(i); return ((IDS.length - 2) / 2 - k) * 30 * Math.min(1, e * 1.6) }
function bind() {
  for (const e of ['hashchange', 'popstate']) addEventListener(e, () => location.reload()); addEventListener('resize', () => { stage.resize(); layout() }); new ResizeObserver(layout).observe($('#tools'))
  document.addEventListener('click', e => { const t = e.target.closest('[data-mod],[data-part],[data-det],[data-flow],[data-home],[data-cmp],[data-build],[data-bexit],[data-bstep],[data-bmod],[data-ship],[data-ruler],[data-rk],[data-bp],[data-sheet],[data-bpart],[data-mat],[data-bat],[data-play],[data-lay]'); if (t && !t.closest('#labels')) act(t) }); bindBuild(); $('#matb').onclick = () => openMat(S.mat == null ? '' : '-'); $('#bpb').onclick = () => openBp(S.level === 'ship' ? null : S.code, S.part); $('#bpp').onclick = () => sheetStep(-1); $('#bpn').onclick = () => sheetStep(1); $('#bps').onchange = e => { openBp(e.target.value || null); e.target.blur() }; $('#bpo').onclick = () => bp.zoom(1 / 1.5); $('#bpi').onclick = () => bp.zoom(1.5); $('#bpf').onclick = () => bp.fit(); $('#home').onclick = () => { if (bench.on) bench.close(true); if (S.bp) openBp(); else if (build.on) endBuild(true); else if (S.mat != null) openMat('-'); else if (S.cmp) compare(); else { go({ level: 'ship' }); if (S.explode) setExplode(0); else fly(defaultView(), 1.4) } }; $('#cmp').onclick = compare
  $('#labels').addEventListener('click', e => { const l = labs[e.target.closest('.lb')?.dataset.l]; if (!l) return; if (build.on) { if (!build.code) { const r = tagGo(l.id); if (isBot(r)) openDet(r); else if (r) openPart(r) } return } if (l.id.startsWith('mat:')) return void openMat(l.id.slice(4)); if (S.cmp && !models[l.id]) return; if (l.id === '_det') go({ level: 'detail', code: detOf(S.code).id }); else if (S.level === 'ship') go({ level: 'module', code: l.id }); else act({ dataset: { part: l.id } }) })
  $('#labels').addEventListener('pointerover', e => { const l = labs[e.target.closest('.lb')?.dataset.l]; if (l) setHover(l.id, null) }); $('#labels').addEventListener('pointerout', () => setHover(null))
  $('#strip').addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); act(e.target.closest('[data-mod]')) } }); $('#strip').addEventListener('pointerover', e => { const g = e.target.closest('[data-mod]'); if (g && S.level === 'ship') setHover(g.dataset.mod) }); $('#strip').addEventListener('pointerout', () => setHover(null))
  $('#panel').addEventListener('pointerover', e => { const t = e.target.closest('.pl [data-part],.pl [data-mod],.steps [data-mod]'); setHover(t ? t.dataset.part ?? t.dataset.mod : null) }); $('#panel').addEventListener('pointerleave', () => setHover(null))
  $('#exr').addEventListener('input', e => { setExplode(+e.target.value, true); if (S.flow) flows.set(FLOWS.find(f => f.id === S.flow), offsets()) })
  $('#exr').addEventListener('change', () => { if (S.explode > .35) { const f = fitNow(stage.cam.position.clone().sub(stage.ctl.target).normalize()); if (f) fly(f, .9) } })
  $('#cut').onclick = () => { if (layers.on) { lay.off(); put() } S.cut = !S.cut; if (S.cut && S.level === 'ship') idle(true); if (S.cut && S.flow) act({ dataset: { flow: '' } }); ui(); lights(); fly(defaultView(), 1.3) }
  $('#spin').onclick = () => { S.spin = !S.spin; bar() }; $('#lab').onclick = () => { S.labels = !S.labels; bar() }; $('#bg').onclick = () => { const k = S.level === 'detail' ? 'detail' : 'space'; S.paper[k] = !S.paper[k]; bar() }
  addEventListener('keydown', e => { if (S.bp) { if (e.target.matches('select')) return; if (e.key === 'Escape') { if (bp.part) act({ dataset: { bpart: '' } }); else closeBp() } else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); sheetStep(e.key === 'ArrowRight' ? 1 : -1) } else if (e.key === '+' || e.key === '=') bp.zoom(1.4); else if (e.key === '-') bp.zoom(1 / 1.4); else if (e.key === '0') bp.fit(); return } if (S.ruler) { if (e.key === 'Escape') toggleRuler(false); else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); ruler.to(ruler.i + (e.key === 'ArrowRight' ? 1 : -1)) } return } if (build.on) { if (e.key === 'Escape') endBuild(); else if (e.key === ' ' && !e.target.closest('button')) { e.preventDefault(); playBuild() } else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); seekBuild(build.idx + (e.key === 'ArrowRight' ? 1 : -1)) } return } if (e.target.matches('input') && e.key.startsWith('Arrow')) return; if (S.mat != null) { if (e.key === 'Escape') openMat(S.mat ? '' : '-'); else if (S.mat && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) { const L = MAT[S.mat].fuel ? bom.fuel : bom.list; openMat(L[(L.indexOf(S.mat) + (e.key === 'ArrowRight' ? 1 : -1) + L.length) % L.length]) } return } if (e.key === 'Escape') { if (S.part) act({ dataset: { part: '' } }); else if (S.level === 'detail') { if (S.bT != null) startBuild(null, S.bT); else go({ level: 'module', code: INFO[S.code].host }) } else if (S.level === 'module') go({ level: 'ship' }); else if (S.flow) act({ dataset: { flow: '' } }) } else if (S.level === 'module' && !S.part && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) { const L = IDS.filter(i => models[i] && INFO[i]), i = L.indexOf(S.code); go({ level: 'module', code: L[(i + (e.key === 'ArrowRight' ? 1 : -1) + L.length) % L.length] }) } })
  const c = $('#gl'); let dn = null, mv = null, moved = false
  c.addEventListener('pointerdown', e => { dn = [e.clientX, e.clientY]; moved = false }); c.addEventListener('pointermove', e => { mv = [e.clientX, e.clientY]; if (dn && Math.hypot(mv[0] - dn[0], mv[1] - dn[1]) > 5) moved = true; S.mouse = dn ? null : mv }); c.addEventListener('pointerleave', () => { S.mouse = null; setHover(null) })
  addEventListener('pointerup', e => { const d = dn; dn = null; if (!d || moved || e.target !== c || !ready || bench.on) return; const mk = S.mat != null && bom.pick(e.clientX, e.clientY, stage.cam); if (mk) return void openMat(mk); const h = hitInfo(pickAt(e.clientX, e.clientY)); if (h && !h.go) return; if (build.on) { if (h && !build.code) openPart(h.go.code); return } if (h) { if (S.level === 'ship') go(h.go); else if (h.go.part === S.part) lay.tap(); else { S.part = h.go.part; go(h.go, { keep: true }) } } else if (S.part) act({ dataset: { part: '' } }) })
  c.addEventListener('dblclick', () => { if (S.part && !bench.on) reveal(S.part) }); for (const e of ['pointermove', 'pointerdown', 'wheel', 'keydown', 'touchstart']) addEventListener(e, () => { awake = performance.now() }, { passive: true, capture: true }); stage.ctl.addEventListener('start', () => { tween = null; build.drag = true }); stage.ctl.addEventListener('end', () => build.drag = false)
}
function setHover(key, info) {
  hover = key; const t = $('#tip'); if (info && S.mouse) { t.innerHTML = `<b>${esc(info.name)}</b>${esc(info.sub)}`; t.hidden = false; const x = Math.min(S.mouse[0] + 16, innerWidth - 290), y = Math.min(S.mouse[1] + 18, innerHeight - 90); t.style.transform = `translate(${x}px,${y}px)` } else t.hidden = true; $('#gl').classList.toggle('hot', !!info)
}
const proxiesOf = key => { if (!key) return []; const out = []; for (const o of Object.values(models)) { if (!o.root.visible) continue; if (o.code === XC) continue; if (S.level === 'ship') { for (const q of o.objs) if ((key === AX) ? q.part === 'spine' : o.code === key) out.push(...q.proxies.filter(p => p.visible)) } else if (o.code === S.code && layers.on && layers.part === key && layers.model === o) out.push(...layers.proxies); else if (o.code === S.code) for (const q of o.parts.get(key)?.objs ?? []) out.push(...q.proxies.filter(p => p.visible)) } return out }

// ------------------------------------------------------------ 每格
let last = 0, fr = 0, awake = 0, skip = false
function loop(ms) {
  requestAnimationFrame(loop); const dt = Math.min(.1, (ms - last) / 1000 || .016), raw = ms - last; last = ms; if (S.ruler) { ruler.draw(dt); return } if (S.bp) { bp.frame(dt, raw); return } if (bench.on) { bench.frame(dt); stage.render(dt); stage.adapt(raw); return }
  const calm = ms - awake > 5000 && !tween && !build.on && !S.flow && cur.explode === S.explode && slide.f === slide.to && !(S.spin && S.level === 'ship' && !S.cut && !reduce); skip = calm && !skip; if (skip) { last = ms - raw; return }      // 沒人動的時候每兩格畫一格
  step(dt); slosh.tick(dt, S.explode - cur.explode); stage.render(dt); drawLabels(); document.body.classList.toggle('moving', S.level === 'module' && slide.f < .93); fr++
  if (fr > 60 && !calm) stage.adapt(raw)
}
function step(dt) {
  const k = 1 - Math.exp(-dt * 5.5); if (tween) { tween.k = Math.min(1, tween.k + dt / tween.dur); tween.f(tween.k); if (tween.k >= 1) tween = null } stage.ctl.update(dt); mats.time.value += dt; flows.t.value += dt
  if (build.on) { if (build.tick(dt)) onStage(); if (build.play && !tween && !build.drag && !reduce) { const o = stage.cam.position.clone().sub(stage.ctl.target).applyAxisAngle(UP, dt * .012); stage.cam.position.copy(stage.ctl.target).add(o) } if (fr % 6 === 0) buildBar(); }
  cur.explode += (S.explode - cur.explode) * k; if (Math.abs(S.explode - cur.explode) < 5e-4) cur.explode = S.explode
  const spin = build.on ? !build.code && !!build.stageNow.spin && build.play && (build.idx > CFG.spinFrom || build.T - build.idx > .12) : S.spin && !S.cut && S.explode < .01 && !reduce && !layers.on && !layers.busy; const hold = layers.on || layers.busy || build.on && !build.code && build.stageNow.spin; for (const [key, rate] of [['spinA', 2 * Math.PI / 108], ['spinB', 2 * Math.PI / 73]]) if (spin) cur[key] += dt * rate * (build.on ? 3 : 1); else if (!hold) cur[key] += (Math.round(cur[key] / (2 * Math.PI)) * 2 * Math.PI - cur[key]) * k      // 居住筒 108 秒一圈，醫院環 73 秒
  slide.f += (slide.to - slide.f) * (1 - Math.exp(-dt * 3.2)); if (Math.abs(slide.to - slide.f) < .002) slide.f = slide.to; let ch = false; const det = S.level === 'detail'
  for (const i of IDS) {
    const o = models[i]; if (!o) continue; const n = IDS.indexOf(i), me = S.level === 'module' && i === S.code && !o.wait
    if (i === AX) o.root.visible = me && slide.f > .3; else { const away = slide.i === IDS.length - 1 ? (n < IDS.length / 2 - .5 ? 1 : -1) : Math.sign(slide.i - n); const sp = S.level === 'ship' ? spread(i, cur.explode) : 0, x = o.x0 + sp + (n === slide.i ? 0 : away * 900 * slide.f ** 2); if (x !== o.root.position.x) { o.moveTo(x); ch = true } o.root.visible = !det && (n === slide.i || slide.f < .985) }
    if (!o.root.visible || build.on) continue; const e = S.level === 'ship' ? (o.loaded.int && o.ready ? inner(cur.explode) : 0) : me ? cur.explode : 0; if (o.pose(e, S.level === 'ship' ? S.cut : me && S.cut && slide.f > .7, CFG.spinB.includes(i) ? cur.spinB : cur.spinA, me || (S.level === 'ship' && (S.cut || e > 0)))) ch = true; if (o.tick(dt)) ch = true
  }
  layers.tick(dt); if (build.on) { build.angA = cur.spinA; build.angB = cur.spinB; if (build.apply(dt)) ch = true }
  if (models[XC]) { const o = models[XC]; o.root.visible = S.cmp && S.level === 'ship' && !!o.ready && !build.on; if (o.root.visible && o.pose(0, false, 0)) ch = true }
  if (det && !build.on && models[S.code]?.ready && (models[S.code].pose(cur.explode, S.cut, 0) | models[S.code].tick(dt))) ch = true
  const objs = Object.values(models).reduce((s, o) => s + o.objs.length, 0); if (ch || objs !== stage._n) { stage._n = objs; stage.sd = 3; if (build.on ? fr % 8 === 0 : S.level !== 'ship' || fr % 3 === 0) stage.shadowDirty = 1 } else if (stage.sd > 0) { if (!--stage.sd) stage.shadowDirty = 1 } else if (spin && fr % 6 === 0) stage.shadowDirty = 1
  const pp = det ? S.paper.detail : S.paper.space; cur.paper += ((pp ? 1 : 0) - cur.paper) * (det ? 1 : k); stage.skyU.paper.value = cur.paper; const U = stage.focus.uniforms
  cur.dim += (((S.part && S.level !== 'ship') || (S.mat && !MAT[S.mat].fuel) ? 1 : 0) - cur.dim) * k; cur.odim += ((S.flow ? 1 : 0) - cur.odim) * k; U.get('dim').value = cur.dim * .82; U.get('odim').value = cur.odim * .8; flows.op.value = cur.odim
  if (S.mouse && !tween && ms() - lastPick > 90 && !(S.mouse[0] === step.x && S.mouse[1] === step.y)) { lastPick = ms(); [step.x, step.y] = S.mouse; const mk = S.mat != null && bom.pick(...S.mouse, stage.cam), h = mk ? { key: null, name: MAT[mk].n, sub: `${bom.f(bom.all[mk])}，${MAT[mk].s}` } : hitInfo(pickAt(...S.mouse)); setHover(h?.key ?? null, h) }
  for (const o of Object.values(models)) if (o.root.visible) o.syncProxy(); const sel = S.level !== 'ship' ? proxiesOf(S.part) : S.mat ? matSel() : [], hov = hover && hover !== S.part ? proxiesOf(hover) : []
  stage.drawMask(sel, hov); stage.drawOver(!!S.flow || cur.odim > .01)
}
const matSel = () => { const o = bom.main(S.mat).flatMap(proxiesOf); if (bom.cubes[S.mat]) o.push(bom.cubes[S.mat]); return o }
const ms = () => performance.now(), UP = new THREE.Vector3(0, 1, 0)

// ------------------------------------------------------------ 建造過程
const BOTTAG = BOTS.length ? { seed0: 'R01', child0: 'R01', bee: 'R03', sail: 'R04', beetle: 'R05', spiderA: 'R06', spiderC: 'R06', proto: 'R08', dwarf: 'R08', pulsar: 'N10', rescue: 'N03' } : {}
/** 建造標籤點下去要去哪裡：艙段組裝、施工機器，或沒有 */
const tagGo = k => BOTTAG[k] ?? (IDS.includes(k.split(':')[0]) ? k.split(':')[0] : null)
const howCard = (code, t, d) => `<button class="how2" data-build="${code ?? ''}"><b>${t}</b><span>${d}</span></button>`
async function startBuild(code = null, T = 0) {
  const tk = startBuild.t = (startBuild.t ?? 0) + 1; if (build.on && !build.code && code) S.bT = build.T; if (!build.on) build.page = isBot(code) && S.level === 'detail'; else if (!build.code) build.page = false
  lay.off(); offMat(); if (build.on) quitBuild(); const lv = code ? isBot(code) ? 'detail' : 'module' : 'ship'; if (S.level !== lv || S.code !== code) await go(code ? { level: lv, code } : { level: 'ship' }); if (tk !== startBuild.t) return
  Object.assign(S, { part: null, flow: null, cmp: false, explode: 0, cut: !!code }); flows.set(null); cur.explode = 0
  if (!code && !build.ob) { const n = build.X.size(['ext']); let k = 0; const b = $('#busy'); b.hidden = false; try { await build.loadYard(q => { k += q; b.firstChild.style.width = `${k / n * 100}%`; b.lastChild.textContent = `載入${CFG.yardName} ${(k / 1e6).toFixed(1)} / ${(n / 1e6).toFixed(1)} MB` }) } finally { b.hidden = true } if (tk !== startBuild.t) return }
  build.enter(code); build.seek(T); build.play = !reduce; if (reduce) build.T = build.idx + .92; onStage(); if (!code) warm()
}
/** 先把「長出來」的著色器編譯好，播放時才不會頓 */
async function warm() { if (warm.d) return; warm.d = true; build.wait = true; build.plan(); await compile([...build.P, ...build.Y]); build.wait = false; ensure() }
async function compile(groups) {
  const back = []; for (const g of groups) for (const o of g.objs) { build.dress(o, g, .5); back.push(...o.meshes) } const p = stage.compile().catch(() => { }), q = back.filter(q => q.userData.mat); for (const m of q) { m.material = m.userData.mat; m.customDepthMaterial = undefined } await p; await stage.compile().catch(() => { })
}
/** 載入某艙段的內部，連著色器一起準備好 */
const full = c => models[c].full ??= (async () => { await models[c].load(['ext', 'int']); await compile(build.groups(c)); models[c].ok = true })()
async function ensure() {      // 這一步需要的內部模型先載好，時間軸等它
  const i = build.idx, L = build.needs().filter(c => !models[c].ok)
  if (L.length) { build.wait = true; try { for (const c of L) { await need(models[c], ['ext', 'int'], INFO[c].name); await full(c) } } finally { if (build.on && build.idx === i) build.wait = false } } else build.wait = false
  if (build.on && !build.code && innerWidth > 820) for (const k of [1, 2, 3]) for (const c of build.needs(i + k)) if (!models[c].ok) { await full(c); if (!build.on || build.idx !== i) return }
}
function onStage() {
  build.busy = false; ensure(); const st = build.stageNow; history.replaceState(null, '', `#build${build.code ? '-' + build.code : ''}${build.idx ? '.' + (build.idx + 1) : ''}`); ui(); layout(); lights()
  if (build.code) { stage.frameLight(new THREE.Vector3(models[build.code].x0, 0, 0), POS[build.code] ? Math.max(POS[build.code].len, POS[build.code].r * 2) * .95 : radius(models[build.code]) * 1.35); if (!build.idx || !onStage.m) { const v = defaultView(); fly(isBot(build.code) ? { ...v, r: v.r * 1.22 } : v, 1.4) } onStage.m = true }
  else { onStage.m = false; const v = st.view; stage.frameLight(new THREE.Vector3(v.target[0], v.target[2], -v.target[1]), st.light); fly(pose(v), 2.4) }
}
function seekBuild(i, play) { build.seek(clampN(i, 0, build.stages.length - 1) + (reduce ? .92 : 0)); if (play && !reduce) build.play = true; onStage() }
function playBuild() { if (build.T >= build.stages.length - .01) return seekBuild(0, true); build.play = !build.play; buildBar() }
function openPart(code) { S.bT = build.code ? S.bT : build.T; startBuild(code) }
function quitBuild() { build.leave(); lights(); onStage.m = false }
/** 結束：從艙段組裝回到它的來處 */
function endBuild(home) { const code = build.code, T = S.bT; startBuild.t = (startBuild.t ?? 0) + 1; if (code && T != null && !home && !build.page) { S.bT = null; return void startBuild(null, T) } if (!build.page || home) S.bT = null; quitBuild(); S.cut = !!code && !home && !isBot(code); if (code && home) return void go({ level: 'ship' }); history.replaceState(null, '', code ? `#${code}` : location.pathname + location.search); ui(); layout(); arrange(); fly(defaultView(), 1.8); if (!code) idle() }
function buildBar() {
  const n = build.stages.length, r = $('#btr'), p = $('#btp'); r.max = n; if (document.activeElement !== r || build.play) r.value = build.T; r.style.setProperty('--v', `${build.T / n * 100}%`); r.style.setProperty('--n', n); const end = build.T >= n - .01
  const t = build.play ? '暫停' : end ? '重播' : '播放'; if (p.textContent !== t) p.textContent = t; $('#bty').textContent = build.code ? `${build.idx + 1} / ${n}` : `第 ${build.year().toLocaleString('en-US')} 年`; $('#bts').textContent = `${build.speed}×`
  const M = {}; for (const g of document.querySelectorAll('#strip g[data-mod]')) { const c = g.dataset.mod, q = build.code ? 1 : M[c] = build.progress(c); g.style.setProperty('--p', q.toFixed(2)); g.classList.toggle('go', !build.code && build.front.some(f => f.code === c || (f.sweep && c === AX))) }
}
function buildPanel(I) {
  const i = build.idx, st = build.stageNow
  if (build.code) return `<button class="back" data-bexit>‹ ${S.bT != null && !build.page ? '回到全船建造' : esc(I.name)}</button><h2 class="bh">${esc(I.name)}怎麼組裝</h2><ol class="bs">${STEPS[build.code].map((s, k) => `<li class="${k === i ? 'on' : k < i ? 'ok' : ''}"><button data-bstep="${k || '0.0'}"><i>${k + 1}</i><b>${esc(s.n)}</b></button>${k === i ? `<p>${esc(s.d)}</p>${bom.step(build.code, k)}` : ''}</li>`).join('')}</ol>${bom.sum(build.code, true)}${isBot(build.code) ? '' : '<p class="note">近側外殼先拿掉，裝到最後才會合上。</p>'}<div class="nav">${nb(-1)}${nb(1)}</div>`
  return `<button class="back" data-bexit>‹ 結束建造過程</button><h2>${i + 1}. ${esc(st.n)}</h2><p class="tag">第 ${(st.y[0] || 1).toLocaleString('en-US')}–${st.y[1].toLocaleString('en-US')} 年</p><p>${esc(st.d)}</p><h3>為什麼現在做</h3><p>${esc(st.w)}</p>${stats(st.f)}${bom.stage(i)}${(st.see ? [...new Set([st.see, ...(st.out ? [] : st.do.map(d => d[0] === 'spine' ? AX : d[0]))])] : []).map(c => `<button class="how2" data-bmod="${c}"><b>${esc(INFO[c].name)}怎麼組裝</b><span>${STEPS[c].length} 個步驟，一層一層看</span></button>`).join('')}${botGrid(st.bots, '這一步用到的機器', '點進去可以拆開看')}
    <h3>${CFG.years.toLocaleString('en-US')} 年工期 <small>點一下跳到那一段</small></h3><ol class="gt">${STAGES.map((s, k) => `<li><button data-bstep="${k || '0.0'}" class="${k === i ? 'on' : ''}"><span>${k + 1}. ${esc(s.n)}</span><em style="--a:${s.y[0] / CFG.years * 100}%;--b:${(s.y[1] - s.y[0]) / CFG.years * 100}%"></em></button></li>`).join('')}</ol><p class="note">年份與數量是依船的設定推算出來的科幻情節，沒有真實工程依據。</p>`
}
const nb = d => { const L = isBot(build.code) ? BOTS : IDS, k = L[(L.indexOf(build.code) + d + L.length) % L.length]; return `<button data-bmod="${k}">${d < 0 ? '上' : '下'}一${isBot(k) ? '台' : '段'}<br><b>${esc(INFO[k].name)}</b></button>` }
function bindBuild() {
  $('#how').onclick = () => startBuild(S.level === 'ship' ? null : S.code); $('#btp').onclick = playBuild; $('#btb').onclick = () => seekBuild(build.idx - (build.T - build.idx < .25 ? 1 : 0), true); $('#btn').onclick = () => seekBuild(build.idx + 1, true); $('#btx').onclick = () => endBuild(); $('#bts').onclick = () => { build.speed = { 1: 2, 2: .5, .5: 1 }[build.speed]; buildBar() }
  let was = false; const r = $('#btr'); r.addEventListener('pointerdown', () => { was = build.play; build.play = false }); r.addEventListener('input', () => { const a = build.idx; build.T = clampN(+r.value, 0, build.stages.length - 1e-4); build.jump = true; if (build.idx !== a) onStage(); buildBar() }); r.addEventListener('change', () => { if (was) build.play = true; was = false; r.blur(); buildBar() })
}
boot().catch(e => { console.error(e); $('#lt').textContent = `載入失敗：${e.message}` })
window.__ship = { get bench() { return bench }, get slosh() { return slosh }, get layers() { return layers }, get lay() { return lay }, playGo, get bom() { return bom }, openMat, get bp() { return bp }, openBp, closeBp, get build() { return build }, startBuild, seekBuild, S, go, get stage() { return stage }, models, setExplode, cur, place, step, ui, act, run(t = 2) { for (let i = 0; i < t * 30; i++) step(1 / 30); stage.shadowDirty = 2; stage.render(.03); stage.render(.03); for (let i = 0; i < 30; i++) drawLabels() } }
