import * as THREE from 'three'
import { Stage } from './stage.js'
import { Materials } from './materials.js'
import { Model } from './model.js'
import { Flows } from './flows.js'
import { MODULES, SIL, HERO, FLOWS, TUNE } from './ship.js'

const $ = s => document.querySelector(s), BASE = import.meta.env.BASE_URL, reduce = matchMedia('(prefers-reduced-motion:reduce)').matches
const INFO = Object.fromEntries(Object.entries(import.meta.glob('./data/*.json', { eager: true, import: 'default' })).map(([k, v]) => [k.match(/([MDX]\d\d)/)[1], v]))
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`)
const POS = Object.fromEntries(MODULES.map(m => [m.id, m])), IDS = MODULES.map(m => m.id)
const S = { level: 'ship', code: null, part: null, explode: 0, cut: false, spin: true, labels: true, paper: { space: false, detail: true }, flow: null, cmp: false }
const cur = { explode: 0, paper: 0, spinA: 0, spinB: 0, dim: 0, odim: 0 }
let stage, mats, man, models = {}, flows, hover = null, tween = null, ready = false, lastPick = 0
const partInfo = (code, id) => INFO[code]?.parts.find(p => p.id === id)
const partNo = (code, id) => INFO[code]?.parts.findIndex(p => p.id === id) + 1

// ------------------------------------------------------------ 啟動
async function boot() {
  const [defs, m] = await Promise.all([fetch(`${BASE}materials.json`).then(r => r.json()), fetch(`${BASE}models/manifest.json`, { cache: 'no-cache' }).then(r => r.json())]); man = m
  stage = new Stage($('#gl')); mats = new Materials(defs, BASE, Math.min(8, stage.r.capabilities.getMaxAnisotropy())); flows = new Flows(stage.overScene)
  for (const q of MODULES) if (man[q.id]) { const o = models[q.id] = new Model(q.id, man[q.id], mats, BASE); o.x0 = q.id === 'M13' ? 0 : q.x; o.moveTo(o.x0); o.root.visible = q.id !== 'M13'; stage.scene.add(o.root); stage.pickScene.add(o.proxy) }
  for (const c in man) INFO[c] ??= { id: c, name: c, tagline: '', summary: '', stats: [], parts: man[c].parts.map(id => ({ id, name: id, role: '', desc: '' })) }
  if (man.X01) { const o = models.X01 = new Model('X01', man.X01, mats, BASE); o.x0 = 0; o.root.position.set(48, -38, 118); o.root.updateMatrix(); o.root.visible = false; stage.scene.add(o.root); stage.pickScene.add(o.proxy) } else $('#cmp').hidden = true
  buildStrip(); buildFlows(); bind(); layout()
  const list = IDS.filter(i => models[i] && i !== 'M13'), tot = list.reduce((s, i) => s + models[i].size(['ext']), 0); let n = 0
  const deep = parseHash(); await Promise.all(list.map(i => models[i].load(['ext'], b => { n += b; $('#lb').style.width = `${n / tot * 100}%`; $('#lt').textContent = `正在載入船體 ${(n / 1e6).toFixed(1)} / ${(tot / 1e6).toFixed(1)} MB` })))
  ready = true; const v = shipView(); place({ ...v, dist: v.dist * 1.35, az: v.az - 26, el: v.el + 8 })
  go(deep.level ? deep : { level: 'ship' }, { dur: 2.6 }); requestAnimationFrame(loop)
  try { await stage.r.compileAsync(stage.scene, stage.cam) } catch { }
  $('#load').classList.add('off'); setTimeout(() => $('#load').remove(), 900)
  if (S.level === 'ship') idle()
}
/** 外觀看得到之後，背景把內部也載好 */
async function idle(force) { if (innerWidth <= 820 && !force) return; for (const i of IDS) if (models[i]) { await models[i].load(['ext', 'int']); await new Promise(r => setTimeout(r, 120)) } }
async function need(o, groups, what) {
  const tot = o.size(groups); if (!tot) return o.load(groups); let n = 0; const b = $('#busy'); b.hidden = false; const up = () => { b.firstChild.style.width = `${n / tot * 100}%`; b.lastChild.textContent = `載入${what} ${(n / 1e6).toFixed(1)} / ${(tot / 1e6).toFixed(1)} MB` }; up()
  try { await o.load(groups, k => { n += k; up() }) } finally { b.hidden = true }
}
function parseHash() { const h = decodeURIComponent(location.hash.slice(1)), [c, p] = h.split('.'); return models[c] ? { level: 'module', code: c, part: p } : c?.[0] === 'D' && man[c] ? { level: 'detail', code: c, part: p } : {} }

// ------------------------------------------------------------ 視角
const viewOf = (code, name) => man[code]?.views.find(v => v.name === name)
const CMP = { target: [80, -70, -14], dist: 345, az: -72, el: 8, fov: 34 }
const shipView = () => S.cmp ? CMP : ({ ...HERO, dist: S.explode > .3 ? HERO.dist * 1.8 : HERO.dist })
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
  if (S.level === 'ship') return fit(d, IDS.filter(i => i !== 'M13' && models[i]?.ready).map(i => [models[i], models[i].loaded.int ? inner(S.explode) : 0, S.cut, models[i].x0 + spread(i, S.explode)]), .93, .72)
  const o = models[S.code]; return o?.ready ? fit(d, [[o, S.explode, S.cut, o.x0]], S.explode > .35 ? .7 : S.level === 'detail' ? .72 : .8, .92) : null
}
function defaultView() {
  const c = S.code, e = S.explode > .35, x = e && viewOf(c, 'ex')
  if (S.level === 'ship') return (e && !S.cmp && fitNow(dir(HERO))) || pose(shipView())
  const v = x || (S.cut && viewOf(c, 'cut')) || viewOf(c, 'hero') || { target: [0, 0, 0], dist: 100, az: -60, el: 20, fov: 34 }, f = fitNow(dir(v)); if (f) return f
  return pose(S.level === 'detail' ? { ...v, dist: v.dist * 1.18 } : { ...v, dist: v.dist * 1.07 }, S.level === 'module' ? models[c].x0 : 0)
}

// ------------------------------------------------------------ 狀態切換
async function go(n, { dur = 1.6, keep = false } = {}) {
  const prev = { ...S }, chg = n.level !== S.level || n.code !== S.code
  if (n.level !== 'ship' && !man[n.code]) return
  Object.assign(S, { level: n.level, code: n.code ?? null, part: n.part || null }); if (chg) { S.cmp = false; S.flow = null; flows.set(null); S.explode = 0; S.cut = n.level !== 'ship' }
  history.replaceState(null, '', n.level === 'ship' ? location.pathname + location.search : `#${n.code}${S.part ? '.' + S.part : ''}`); ui(); layout()
  if (n.level === 'detail') { const o = models[n.code] ??= Object.assign(new Model(n.code, man[n.code], mats, BASE), { x0: 0, detail: true }); if (!o.root.parent) { o.root.visible = false; stage.scene.add(o.root); stage.pickScene.add(o.proxy) } await need(o, ['all'], '特寫') }
  else if (n.level === 'module') await need(models[n.code], ['ext', 'int'], '內部')
  if (S.level !== n.level || S.code !== (n.code ?? null)) return
  bar()
  if (chg) { arrange(prev); fly(defaultView(), prev.level === 'detail' || n.level === 'detail' ? .01 : dur); if (n.level === 'detail') { const p = defaultView(); stage.cam.position.copy(p.t).addScaledVector(p.d, p.r * 1.5); fly(p, 1.4) } }
  if (S.part && !keep) reveal(S.part)
  if (S.level === 'ship') idle()
}
/** 進入艙段時，其他艙段沿船軸滑開 */
let slide = { f: 0, to: 0, i: -1 }
function arrange() {
  const det = S.level === 'detail'; for (const [c, o] of Object.entries(models)) if (o.detail) o.root.visible = det && c === S.code
  slide.to = S.level === 'module' ? 1 : 0; if (S.level === 'module') { const i = IDS.indexOf(S.code); if (slide.i !== i && slide.f > .5) slide.f = .5; slide.i = i } if (det) slide.f = 1
  lights(); stage.scene.environmentIntensity = det ? 1.15 : .85; stage.key.intensity = det ? 3 : 3.4
  const R = S.level === 'ship' ? 330 : det ? radius(models[S.code]) * 1.35 : Math.max(POS[S.code].len, POS[S.code].r * 2) * .95; stage.frameLight(new THREE.Vector3(S.level === 'module' ? models[S.code].x0 : 0, 0, 0), R)
}
/** 全船剖面時，把四盞燈借給兩個大艙筒 */
const DRUM = [100, 142, 24, 54].map(x => ({ p: [x, -6, -4], color: '#fff0d6', power: 1.5, reach: 26 }))
function lights() { const m = S.level === 'ship' ? null : man[S.code]; stage.setLights(m ? m.lights : S.cut ? DRUM : null, new THREE.Vector3(S.level === 'module' ? models[S.code].x0 : 0, 0, 0), TUNE[S.code]?.light ?? 1) }
function radius(o) { if (o._r) return o._r; const b = new THREE.Box3(); for (const q of o.objs) for (const m of q.meshes) { m.updateWorldMatrix(true, false); if (m.isInstancedMesh) { const s = m.boundingSphere.clone().applyMatrix4(m.matrixWorld); b.expandByPoint(s.center) } else { m.geometry.computeBoundingBox(); b.union(m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld)) } } return o._r = b.getSize(new THREE.Vector3()).length() / 2 }
/** 從清單點零件：藏在裡面的自動切開，再把鏡頭帶過去 */
function reveal(id) {
  const o = models[S.code], P = o?.parts.get(id); if (!P) return
  if (S.level === 'module' && !S.cut && S.explode < .2 && !P.objs.some(q => q.ext)) { S.cut = true; ui() }
  const b = new THREE.Box3(), t = new THREE.Box3(); o.root.updateWorldMatrix(true, true); for (const q of P.objs) { if (S.cut && q.cut) continue; for (const m of q.meshes) { if (m.isInstancedMesh) { m.computeBoundingBox(); t.copy(m.boundingBox) } else { m.geometry.computeBoundingBox(); t.copy(m.geometry.boundingBox) } b.union(t.applyMatrix4(m.matrixWorld)) } } if (b.isEmpty()) return
  const c = b.getCenter(new THREE.Vector3()), r = b.getSize(new THREE.Vector3()).length() / 2, dv = defaultView(), a = o.anchor(id, new THREE.Vector3()); if (a && r > dv.r * .12) c.lerp(a, .35)
  const free = 1 - (stage.shift.x + stage.shift.z) / stage.w; fly({ t: c, d: stage.cam.position.clone().sub(stage.ctl.target).normalize(), r: THREE.MathUtils.clamp(r * 3.6 / Math.sqrt(free), dv.r * .16, dv.r * 1.05) }, 1.2)
}
async function compare() { S.cmp = !S.cmp; if (S.cmp) { S.flow = null; flows.set(null); S.explode = 0; S.cut = false; await need(models.X01, ['ext'], '比例參考') } ui(); fly(defaultView(), 2.2) }
function setExplode(v, user) { const was = S.explode; S.explode = v; $('#exr').value = v; if (was < .35 !== v < .35) fly(defaultView(), 1.6); if (v > .02 && S.level === 'ship') idle(true); if (!user) ui(); bar() }

// ------------------------------------------------------------ 介面
function layout() { const m = innerWidth <= 820, pw = m ? 0 : $('#panel').offsetWidth; stage.setFree(m ? 0 : 0, 60, pw, m ? innerHeight * .42 + 60 : $('#tools').offsetHeight + 6) }
function bar() { $('#exr').style.setProperty('--v', `${S.explode * 100}%`); $('#exo').textContent = `${Math.round(S.explode * 100)}%`; $('#cut').setAttribute('aria-pressed', S.cut); $('#spin').setAttribute('aria-pressed', S.spin); $('#lab').setAttribute('aria-pressed', S.labels); const pp = S.level === 'detail' ? S.paper.detail : S.paper.space; $('#bg').setAttribute('aria-pressed', pp); document.body.classList.toggle('light', pp); $('#cmp').hidden = S.level !== 'ship' || !models.X01; $('#cmp').setAttribute('aria-pressed', S.cmp); $('#spin').hidden = S.cut || S.explode > .01 || !(S.level === 'ship' || S.code === 'M04' || S.code === 'M05'); { const o = models[S.code]; $('#cut').hidden = S.level === 'detail' && !!o?.ready && !o.objs.some(q => q.cut) } }
const stats = a => a?.length ? `<div class="st">${a.map(([k, v]) => `<div><b${[...String(v)].reduce((n, c) => n + (c > '\u2e80' ? 1 : .56), 0) > 7.2 ? ' class="s"' : ''}>${esc(v)}</b><span>${esc(k)}</span></div>`).join('')}</div>` : ''
const plist = code => `<ol class="pl">${INFO[code].parts.map((p, i) => `<li><button data-part="${esc(p.id)}" class="${p.id === S.part ? 'on' : ''}"><i>${i + 1}</i><b>${esc(p.name)}</b><span>${esc(p.role)}</span></button></li>`).join('')}</ol>`
const detOf = code => Object.values(INFO).find(d => d.host === code && man[d.id])
const detCard = d => d ? `<button class="det" data-det="${d.id}"><img src="${BASE}thumbs/${d.id}.jpg" alt="" loading="lazy" onerror="this.remove()"><div><b>放大看：${esc(d.name)}</b><span>${esc(d.scale ?? '')}，有真人比例</span></div></button>` : ''
function ui() {
  $('#exr').value = S.explode; bar(); const P = $('#panel'), I = INFO[S.code]; let h = ''
  const live = IDS.filter(i => models[i] && INFO[i])
  if (S.level === 'ship') {
    if (S.flow) { const f = FLOWS.find(f => f.id === S.flow); h = `<button class="back" data-flow="">‹ 全船總覽</button><h2>${f.name}怎麼走</h2><p>${esc(f.text)}</p><h3>經過的艙段</h3><ol class="steps">${f.steps.map(([m, t]) => `<li><button data-mod="${m}"><b>${esc(INFO[m]?.name ?? m)}</b><span>${esc(t)}</span></button></li>`).join('')}</ol>` }
    else if (S.cmp) h = `<button class="back" data-cmp>‹ 全船總覽</button><h2>50 公里到底有多大</h2><p>旁邊的山和建築都跟船用同一個比例。</p>${INFO.X01.parts.map(p => `<h3>${esc(p.name)} <small>${esc(p.role)}</small></h3><p>${esc(p.desc)}</p>`).join('')}<h3>整艘船 <small>50 公里</small></h3><p>大約是台北車站到新竹湖口的直線距離。用時速 100 公里開車，從船頭到船尾要半小時。</p>`
    else h = `<h2>一艘 50 公里長的船，拆開來看</h2><p>長渡號載著 62 萬人，以 3% 光速飛往 11.9 光年外的天倉五，巡航大約 400 年。它要自己發電、種糧、造零件，還要替整座城市擋住塵埃和輻射。</p>
      <ul class="how"><li><b>點艙段</b><span>直接切開看內部，每個零件都能再點</span></li><li><b>拆解</b><span>拉滑桿，外殼到內部一層層分開</span></li><li><b>剖面</b><span>切掉外殼看內部，關掉就是完整外觀</span></li><li><b>系統</b><span>看電、水、熱、人和貨物怎麼流動</span></li></ul>
      ${stats([['全長', '50 km'], ['乘員', '62 萬人'], ['巡航速度', '3% 光速'], ['乾重', '約 120 億噸'], ['自轉一圈', '108 秒'], ['散熱能力', '約 75 TW']])}
      <p style="font-size:14px;color:var(--mut)">50 公里大約是台北車站到新竹湖口的直線距離。</p>
      <h3>艙段 <small>由船頭到船尾</small></h3><ol class="pl">${live.map(i => `<li><button data-mod="${i}"><i>${IDS.indexOf(i) + 1}</i><b>${esc(INFO[i].name)}</b><span>${esc(INFO[i].tagline)}</span></button></li>`).join('')}</ol>`
  } else if (S.part && partInfo(S.code, S.part)) {
    const p = partInfo(S.code, S.part), k = partNo(S.code, S.part), n = I.parts.length, a = I.parts[(k - 2 + n) % n], b = I.parts[k % n]
    h = `<button class="back" data-part="">‹ ${esc(I.name)}</button><h2>${esc(p.name)}</h2><div class="role">${esc(p.role)}</div><p>${esc(p.desc)}</p>${stats(p.specs)}<div class="nav"><button data-part="${esc(a.id)}">上一個<br><b>${esc(a.name)}</b></button><button data-part="${esc(b.id)}">下一個<br><b>${esc(b.name)}</b></button></div>${S.level === 'module' ? detCard(detOf(S.code)) : ''}`
  } else {
    const L = live, i = L.indexOf(S.code), a = L[(i - 1 + L.length) % L.length], b = L[(i + 1) % L.length]
    h = `${S.level === 'detail' ? `<button class="back" data-mod="${I.host}">‹ 回到${esc(INFO[I.host]?.name)}</button>` : ''}<h2>${esc(I.name)}</h2><p class="tag">${esc(I.tagline)}</p><p>${esc(I.summary)}</p>${stats(I.stats)}${S.level === 'module' ? detCard(detOf(S.code)) : ''}<h3>零件 <small>${I.parts.length} 項，由外到內</small></h3>${plist(S.code)}${S.level === 'module' ? `<div class="nav"><button data-mod="${a}">上一段<br><b>${esc(INFO[a].name)}</b></button><button data-mod="${b}">下一段<br><b>${esc(INFO[b].name)}</b></button></div>` : ''}`
  }
  const key = [S.level, S.code, S.part, S.flow, S.cmp].join(); if (P.dataset.k !== key) { P.innerHTML = h; P.scrollTop = 0; P.dataset.k = key }
  const host = S.level === 'detail' ? I.host : S.level === 'module' ? S.code : null
  $('#crumb').innerHTML = host ? `<button data-home>全船</button><em>›</em><button data-mod="${host}">${esc(INFO[host]?.name)}</button>${S.level === 'detail' ? `<em>›</em><button data-part="">${esc(I.name)}</button>` : ''}` : ''
  for (const g of document.querySelectorAll('#strip g[data-mod]')) g.classList.toggle('on', g.dataset.mod === host)
  $('#flows').hidden = S.level !== 'ship' || S.cmp; for (const b of document.querySelectorAll('#flows button')) b.setAttribute('aria-pressed', b.dataset.flow === S.flow); $('#tip').hidden = true; buildLabels()
}
function buildStrip() {
  const g = MODULES.filter(m => man[m.id]).sort((a, b) => (b.id === 'M13') - (a.id === 'M13')).map(m => `<g data-mod="${m.id}" tabindex="0" role="button" aria-label="${esc(INFO[m.id]?.name)}"><path transform="translate(${250 + m.x} 20) scale(1 .24)" d="${SIL[m.id]}"/>${m.id !== 'M13' ? `<rect class="hit" x="${250 + m.x - m.len / 2}" y="0" width="${m.len}" height="42"/>` : ''}</g>`).join('')
  let t = ''; for (let k = 0; k <= 50; k += 5) t += `<line x1="${500 - k * 10}" x2="${500 - k * 10}" y1="42" y2="${k % 10 ? 44 : 45.5}"/>${k % 10 ? '' : `<text x="${500 - k * 10}" y="52">${k}${k === 50 ? ' km' : ''}</text>`}`
  $('#strip').innerHTML = `<svg viewBox="-8 0 516 54" preserveAspectRatio="xMidYMid meet"><line x1="0" x2="500" y1="42" y2="42"/>${t}${g}</svg>`
}
function buildFlows() { $('#flows').innerHTML = `<span>看系統怎麼流動</span>${FLOWS.map(f => `<button data-flow="${f.id}" aria-pressed="false" style="--c:${f.color}">${f.name}</button>`).join('')}` }

// ------------------------------------------------------------ 標籤 (兩側引線)
let labs = []; const v3 = new THREE.Vector3()
function buildLabels() {
  const L = $('#labels'), I = INFO[S.code]; labs = []; const add = (id, no, name, get, cls = '') => labs.push({ id, no, name, get, cls })
  if (S.cmp) for (const p of INFO.X01.parts) add(p.id, '', `${p.name}　${p.role}`, o => models.X01.ready && !!models.X01.anchor(p.id, o), 'near')
  if (S.level === 'ship') for (const m of MODULES) { if (S.cmp && m.id !== 'M04' && m.id !== 'M05') continue; if (!models[m.id] || !INFO[m.id]) continue; if (m.id === 'M13') continue; add(m.id, IDS.indexOf(m.id) + 1, INFO[m.id].name, o => { const q = models[m.id]; o.set(q.root.position.x, m.r * .8, m.r * .3); return true }) }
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
    let ok = on && l.get(v3); if (ok && phone && l.id !== S.part && l.id !== '_det') ok = false; if (ok) { v3.project(stage.cam); l.x = (v3.x * .5 + .5) * stage.w; l.py = (-v3.y * .5 + .5) * stage.h; ok = v3.z < 1 && l.x > 8 && l.x < W - 8 && l.py > 40 && l.py < stage.h - stage.shift.w }
    l.el.style.visibility = l.ln.style.visibility = l.pt.style.visibility = ok ? '' : 'hidden'; if (ok) vis.push(l)
  }
  if (S.level === 'ship' || phone) {      // 全船：上方兩排
    vis.sort((a, b) => a.x - b.x); const rows = []; const top = Math.max(T + 20, Math.min(...vis.filter(l => l.cls !== 'near').map(l => l.py), 900) - 150)
    for (const l of vis) { if (l.cls === 'near') { l.tx = Math.max(10, l.x - 12); l.ty = l.py - 62; put(l, l.x, l.py, l.tx + 11, l.ty + 24, true); continue } let r = 0, x = Math.min(W - l.w - 10, Math.max(10, l.x - 12)); while (rows[r] !== undefined && x < rows[r] + 14) r++; rows[r] = x + l.w; l.tx = x; l.ty = top + r * 29; put(l, l.x, l.py, l.tx + 11, l.ty + 24, true) } return
  }
  const cx = vis.reduce((s, l) => s + l.x, 0) / (vis.length || 1), side = [[], []]; vis.sort((a, b) => a.x - b.x).forEach((l, i) => side[i < vis.length / 2 ? 0 : 1].push(l))
  side.forEach((a, s) => { a.sort((p, q) => p.py - q.py); const h = 32, n = a.length; if (!n) return; let y = a.map(l => l.py); for (let k = 0; k < 24; k++) { for (let i = 1; i < n; i++) { const o = h - (y[i] - y[i - 1]); if (o > 0) { y[i] += o / 2; y[i - 1] -= o / 2 } } y[0] = Math.max(T, y[0]); y[n - 1] = Math.min(B, y[n - 1]) } for (let i = 1; i < n; i++) y[i] = Math.max(y[i], y[i - 1] + h * .82)
    a.forEach((l, i) => { l.tx = s ? W - l.w - 18 : 18; l.ty = y[i] - 14; l.el.classList.toggle('r', !!s); put(l, l.x, l.py, s ? l.tx - 6 : l.tx + l.w + 6, y[i]) }) })
}
function put(l, x, y, ex, ey, vert) { l.y = l.y == null ? l.ty : l.y + (l.ty - l.y) * .25; const dy = l.y - l.ty; l.el.style.transform = `translate(${l.tx.toFixed(1)}px,${l.y.toFixed(1)}px)`; const kx = vert ? ex : ex + (x > ex ? 1 : -1) * Math.min(26, Math.abs(x - ex) * .5); l.ln.setAttribute('points', vert ? `${ex},${ey + dy} ${ex},${y - Math.min(30, Math.abs(y - ey) * .4)} ${x},${y}` : `${ex},${ey + dy} ${kx},${ey + dy} ${x},${y}`); l.pt.setAttribute('cx', x); l.pt.setAttribute('cy', y) }

// ------------------------------------------------------------ 互動
function hitInfo(P) {      // 點到的零件 → 可前往的目標
  if (!P) return null; const c = P.model.code
  if (c === 'X01') { const p = partInfo(c, P.part); return { key: '_', name: p.name, sub: p.role, go: null } }
  if (S.level === 'ship') { const m = P.part === 'spine' && models.M13 ? 'M13' : c; return INFO[m] && { key: m, name: INFO[m].name, sub: INFO[m].tagline, go: { level: 'module', code: m } } }
  const p = partInfo(c, P.part); return p && { key: P.part, name: p.name, sub: p.role, go: { level: S.level, code: c, part: P.part } }
}
function pickAt(x, y) { for (const o of Object.values(models)) o.syncProxy(); return Model.byId.get(stage.pick(x, y)) }
function act(t) {
  const d = t.dataset
  if ('cmp' in d) compare(); else if ('home' in d) { if (S.cmp) compare(); go({ level: 'ship' }) } else if ('flow' in d) { S.flow = d.flow || null; flows.set(FLOWS.find(f => f.id === S.flow), offsets()); if (S.flow && S.cut) S.cut = false; ui() }
  else if (d.det) go({ level: 'detail', code: d.det }); else if (d.mod) go({ level: 'module', code: d.mod }); else if ('part' in d) { const same = S.part === d.part; S.part = d.part || null; go({ level: S.level, code: S.code, part: S.part }, { keep: same }); if (!S.part) fly(defaultView(), 1.1) }
}
const offsets = () => Object.fromEntries(IDS.filter(i => models[i] && i !== 'M13').map(i => [i, spread(i, S.explode)]))
const spread = (i, e) => { const k = IDS.indexOf(i); return (5.5 - k) * 30 * Math.min(1, e * 1.6) }
function bind() {
  addEventListener('resize', () => { stage.resize(); layout() }); new ResizeObserver(layout).observe($('#tools'))
  document.addEventListener('click', e => { const t = e.target.closest('[data-mod],[data-part],[data-det],[data-flow],[data-home],[data-cmp]'); if (t && !t.closest('#labels')) act(t) }); $('#home').onclick = () => { if (S.cmp) compare(); else { go({ level: 'ship' }); if (S.explode) setExplode(0); else fly(defaultView(), 1.4) } }; $('#cmp').onclick = compare
  $('#labels').addEventListener('click', e => { const l = labs[e.target.closest('.lb')?.dataset.l]; if (!l) return; if (S.cmp && !models[l.id]) return; if (l.id === '_det') go({ level: 'detail', code: detOf(S.code).id }); else if (S.level === 'ship') go({ level: 'module', code: l.id }); else act({ dataset: { part: l.id } }) })
  $('#labels').addEventListener('pointerover', e => { const l = labs[e.target.closest('.lb')?.dataset.l]; if (l) setHover(S.level === 'ship' ? l.id : l.id, null) }); $('#labels').addEventListener('pointerout', () => setHover(null))
  $('#strip').addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); act(e.target.closest('[data-mod]')) } }); $('#strip').addEventListener('pointerover', e => { const g = e.target.closest('[data-mod]'); if (g && S.level === 'ship') setHover(g.dataset.mod) }); $('#strip').addEventListener('pointerout', () => setHover(null))
  $('#panel').addEventListener('pointerover', e => { const t = e.target.closest('.pl [data-part],.pl [data-mod],.steps [data-mod]'); setHover(t ? t.dataset.part ?? t.dataset.mod : null) }); $('#panel').addEventListener('pointerleave', () => setHover(null))
  $('#exr').addEventListener('input', e => { setExplode(+e.target.value, true); if (S.flow) flows.set(FLOWS.find(f => f.id === S.flow), offsets()) })
  $('#exr').addEventListener('change', () => { if (S.explode > .35) { const f = fitNow(stage.cam.position.clone().sub(stage.ctl.target).normalize()); if (f) fly(f, .9) } })
  $('#cut').onclick = () => { S.cut = !S.cut; if (S.cut && S.level === 'ship') idle(true); if (S.cut && S.flow) act({ dataset: { flow: '' } }); ui(); lights(); fly(defaultView(), 1.3) }
  $('#spin').onclick = () => { S.spin = !S.spin; bar() }; $('#lab').onclick = () => { S.labels = !S.labels; bar() }; $('#bg').onclick = () => { const k = S.level === 'detail' ? 'detail' : 'space'; S.paper[k] = !S.paper[k]; bar() }
  addEventListener('keydown', e => { if (e.target.matches('input') && e.key.startsWith('Arrow')) return; if (e.key === 'Escape') { if (S.part) act({ dataset: { part: '' } }); else if (S.level === 'detail') go({ level: 'module', code: INFO[S.code].host }); else if (S.level === 'module') go({ level: 'ship' }); else if (S.flow) act({ dataset: { flow: '' } }) } else if (S.level === 'module' && !S.part && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) { const L = IDS.filter(i => models[i] && INFO[i]), i = L.indexOf(S.code); go({ level: 'module', code: L[(i + (e.key === 'ArrowRight' ? 1 : -1) + L.length) % L.length] }) } })
  const c = $('#gl'); let dn = null, mv = null, moved = false
  c.addEventListener('pointerdown', e => { dn = [e.clientX, e.clientY]; moved = false }); c.addEventListener('pointermove', e => { mv = [e.clientX, e.clientY]; if (dn && Math.hypot(mv[0] - dn[0], mv[1] - dn[1]) > 5) moved = true; S.mouse = dn ? null : mv }); c.addEventListener('pointerleave', () => { S.mouse = null; setHover(null) })
  addEventListener('pointerup', e => { const d = dn; dn = null; if (!d || moved || e.target !== c || !ready) return; const h = hitInfo(pickAt(e.clientX, e.clientY)); if (h && !h.go) return; if (h) { if (S.level === 'ship') go(h.go); else { S.part = h.go.part === S.part ? null : h.go.part; go({ ...h.go, part: S.part }, { keep: true }) } } else if (S.part) act({ dataset: { part: '' } }) })
  c.addEventListener('dblclick', () => { if (S.part) reveal(S.part) }); stage.ctl.addEventListener('start', () => tween = null)
}
function setHover(key, info) {
  hover = key; const t = $('#tip'); if (info && S.mouse) { t.innerHTML = `<b>${esc(info.name)}</b>${esc(info.sub)}`; t.hidden = false; const x = Math.min(S.mouse[0] + 16, innerWidth - 290), y = Math.min(S.mouse[1] + 18, innerHeight - 90); t.style.transform = `translate(${x}px,${y}px)` } else t.hidden = true; $('#gl').classList.toggle('hot', !!info)
}
const proxiesOf = key => { if (!key) return []; const out = []; for (const o of Object.values(models)) { if (!o.root.visible) continue; if (o.code === 'X01') continue; if (S.level === 'ship') { for (const q of o.objs) if ((key === 'M13') ? q.part === 'spine' : o.code === key) out.push(...q.proxies.filter(p => p.visible)) } else if (o.code === S.code) for (const q of o.parts.get(key)?.objs ?? []) out.push(...q.proxies.filter(p => p.visible)) } return out }

// ------------------------------------------------------------ 每格
let last = 0, slow = 0, fr = 0
function loop(ms) {
  requestAnimationFrame(loop); const dt = Math.min(.1, (ms - last) / 1000 || .016), raw = ms - last; last = ms; step(dt); stage.render(dt); drawLabels(); document.body.classList.toggle('moving', S.level === 'module' && slide.f < .93); fr++
  if (fr > 90 && !document.hidden && raw < 400) { slow = slow * .97 + raw * .03; if (slow > 34 && stage.q.dpr > 1) { stage.setQuality(1, true); slow = 16; fr = 0 } else if (slow > 42 && stage.q.ao) { stage.setQuality(1, false); slow = 16; fr = 0 } }
}
function step(dt) {
  const k = 1 - Math.exp(-dt * 5.5); if (tween) { tween.k = Math.min(1, tween.k + dt / tween.dur); tween.f(tween.k); if (tween.k >= 1) tween = null } stage.ctl.update(dt); mats.time.value += dt; flows.t.value += dt
  cur.explode += (S.explode - cur.explode) * k; if (Math.abs(S.explode - cur.explode) < 5e-4) cur.explode = S.explode
  const spin = S.spin && !S.cut && S.explode < .01 && !reduce; for (const [key, rate] of [['spinA', 2 * Math.PI / 108], ['spinB', 2 * Math.PI / 73]]) if (spin) cur[key] += dt * rate; else cur[key] += (Math.round(cur[key] / (2 * Math.PI)) * 2 * Math.PI - cur[key]) * k      // 居住筒 108 秒一圈，醫院環 73 秒
  slide.f += (slide.to - slide.f) * (1 - Math.exp(-dt * 3.2)); if (Math.abs(slide.to - slide.f) < .002) slide.f = slide.to; let ch = false; const det = S.level === 'detail'
  for (const i of IDS) {
    const o = models[i]; if (!o) continue; const n = IDS.indexOf(i), me = S.level === 'module' && i === S.code
    if (i === 'M13') o.root.visible = me && slide.f > .3; else { const away = slide.i === 12 ? (n < 6 ? 1 : -1) : Math.sign(slide.i - n); const sp = S.level === 'ship' ? spread(i, cur.explode) : 0, x = o.x0 + sp + (n === slide.i ? 0 : away * 900 * slide.f ** 2); if (x !== o.root.position.x) { o.moveTo(x); ch = true } o.root.visible = !det && (n === slide.i || slide.f < .985) }
    if (!o.root.visible) continue; const e = S.level === 'ship' ? (o.loaded.int && o.ready ? inner(cur.explode) : 0) : me ? cur.explode : 0; if (o.pose(e, S.level === 'ship' ? S.cut : me && S.cut && slide.f > .7, i === 'M06' ? cur.spinB : cur.spinA, me || (S.level === 'ship' && (S.cut || e > 0)))) ch = true
  }
  if (models.X01) models.X01.root.visible = S.cmp && S.level === 'ship'
  if (det && models[S.code]?.ready && models[S.code].pose(cur.explode, S.cut, 0)) ch = true
  const objs = Object.values(models).reduce((s, o) => s + o.objs.length, 0); if (ch || objs !== stage._n) { stage._n = objs; stage.sd = 3; if (S.level !== 'ship' || fr % 3 === 0) stage.shadowDirty = 1 } else if (stage.sd > 0) { if (!--stage.sd) stage.shadowDirty = 1 } else if (spin && fr % 6 === 0) stage.shadowDirty = 1
  const pp = det ? S.paper.detail : S.paper.space; cur.paper += ((pp ? 1 : 0) - cur.paper) * (det ? 1 : k); stage.skyU.paper.value = cur.paper; const U = stage.focus.uniforms
  cur.dim += ((S.part && S.level !== 'ship' ? 1 : 0) - cur.dim) * k; cur.odim += ((S.flow ? 1 : 0) - cur.odim) * k; U.get('dim').value = cur.dim * .82; U.get('odim').value = cur.odim * .8; flows.op.value = cur.odim
  if (S.mouse && !tween && ms() - lastPick > 90 && !(S.mouse[0] === step.x && S.mouse[1] === step.y)) { lastPick = ms(); [step.x, step.y] = S.mouse; const h = hitInfo(pickAt(...S.mouse)); setHover(h?.key ?? null, h) }
  for (const o of Object.values(models)) if (o.root.visible) o.syncProxy(); const sel = S.level !== 'ship' ? proxiesOf(S.part) : [], hov = hover && hover !== S.part ? proxiesOf(hover) : []
  stage.drawMask(sel, hov); stage.drawOver(!!S.flow || cur.odim > .01)
}
const ms = () => performance.now()
boot().catch(e => { console.error(e); $('#lt').textContent = `載入失敗：${e.message}` })
window.__ship = { S, go, get stage() { return stage }, models, setExplode, cur, place, step, ui, act, run(t = 2) { for (let i = 0; i < t * 30; i++) step(1 / 30); stage.shadowDirty = 2; stage.render(.03); stage.render(.03); for (let i = 0; i < 30; i++) drawLabels() } }
