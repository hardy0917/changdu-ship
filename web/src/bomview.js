// 材料頁：把每種材料各堆成一塊方塊放在船旁邊，加上說明欄的清單與用料表。
import * as THREE from 'three'
import { MAT, USE, BOM, NOTE, STNOTE, merge, mass, sorted, step, whole, stageUse, amount } from './bom.js'
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`), pct = x => x >= .1 ? `${Math.round(x * 100)}%` : x >= .001 ? `${+(x * 100).toPrecision(1)}%` : '不到 0.1%'
const UNIT = { changdu: 100, beiming: 150e3, tunan: 4.488e10 }      // 1 單位等於幾公尺

export class Bom {
  constructor(key, { mats, INFO, IDS, AX, STAGES, stats }) {
    Object.assign(this, { key, mats, INFO, IDS, AX, STAGES, stats, B: BOM[key] }); const B = this.B
    this.list = B.order.split(' '); this.fuel = B.fuel.split(' ')
    this.use = Object.fromEntries(IDS.map(i => [i, whole(i === AX ? B.axis : i)])); this.all = merge(...Object.values(this.use)); this.total = mass(this.all); this.stages = STAGES.map(s => stageUse(key, s))
    this.list.sort((a, b) => this.all[b] - this.all[a])
  }
  name(c) { return c === this.AX && c !== 'M13' ? '中央軸幹' : this.INFO[c].name }
  f(v) { return amount(this.key, v) }
  // ------------------------------------------------ 3D 方塊
  side(k) { const t = this.all[k] * this.B.kg / 1000; return Math.cbrt(t / MAT[k].rho) / UNIT[this.key] * this.B.cube }
  build(scene) {
    const g = this.group = new THREE.Group(); this.cubes = {}; const L = [...this.fuel, ...this.list].filter(k => MAT[k].rho).map(k => ({ k, s: this.side(k) })).sort((a, b) => b.s - a.s), W = L.reduce((s, q) => s + q.s + 3, 0)
    const rows = [[], []]; let w = 0; for (const q of L) { rows[w > W * .56 ? 1 : 0].push(q); w += q.s + 3 }
    const wide = r => r.reduce((s, q) => s + Math.max(q.s, 1.2) + 4, -4), D = rows[0][0].s, FW = Math.max(...rows.map(wide)) + 8, front = rows[1][0].s
    rows.forEach((r, j) => { let x = -wide(r) / 2; for (const { k, s } of r) { const v = Math.max(s, 1.2), m = new THREE.Mesh(this.box(s), this.mat(k)); m.position.set(x + v / 2, s / 2, j ? D / 2 + 5 + front / 2 : D / 2 - s / 2); m.castShadow = m.receiveShadow = true; m.userData.k = k; g.add(m); this.cubes[k] = m; x += v + 4 } })
    const dz = D + front + 13, slab = new THREE.Mesh(this.box(1, FW, .8, dz), this.mats.get('hull_grey')); slab.position.set(0, -.42, (front + 5) / 2); slab.receiveShadow = true; g.add(slab); this.slab = slab
    g.position.set(56, -34, 48 + D / 2); g.visible = false; scene.add(g); g.updateMatrixWorld(true); this.W = FW; this.D = dz; this.ray = new THREE.Raycaster()
  }
  /** 氣體、玻璃和燃料做成看得透的方塊 */
  mat(k) { const m = MAT[k]; return m.liq || m.fuel || k === 'gl' ? new THREE.MeshStandardMaterial({ color: m.c, transparent: true, opacity: k === 'd' || k === 'h2' ? .3 : .62, roughness: .12, metalness: 0, emissive: m.c, emissiveIntensity: .1 }) : this.mats.get(m.tex) }
  /** 貼圖密度跟方塊大小成比例，小方塊才不會糊 */
  box(s, x = s, y = s, z = s) { const g = new THREE.BoxGeometry(x, y, z), u = g.attributes.uv, n = Math.max(1, Math.max(x, z) / 9); for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * n, u.getY(i) * n); return g }
  view() { return { target: [54, -48 - this.D * .42, -17], dist: Math.max(165, this.W * 1.78), az: -76, el: 17, fov: 34 } }
  anchor(k, o) { const m = this.cubes[k]; if (!m) return false; m.getWorldPosition(o); o.y += m.geometry.parameters.height / 2; return true }
  pick(x, y, cam) { this.ray.setFromCamera(new THREE.Vector2(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2), cam); const h = this.ray.intersectObjects(Object.values(this.cubes))[0]; return h?.object.userData.k ?? null }
  /** 哪些艙段用得最多（要亮起來的） */
  main(k) { const T = this.all[k]; return this.IDS.filter(i => i !== this.AX && (this.use[i][k] ?? 0) / T >= .08) }
  share(i, k) { return (this.use[i]?.[k] ?? 0) / Math.max(...this.IDS.map(j => this.use[j][k] ?? 0)) }
  // ------------------------------------------------ 說明欄
  sw(k) { return `<i style="--c:${MAT[k].c}"></i>` }
  bar(o) { const T = mass(o); return `<div class="mb" aria-hidden="true">${sorted(o).filter(([k, v]) => !MAT[k].fuel && v / T > .004).map(([k, v]) => `<i style="--c:${MAT[k].c};flex:${v / T}"></i>`).join('')}</div>` }
  btn(k, max) { const v = this.all[k], m = MAT[k]; return `<li><button data-mat="${k}">${this.sw(k)}<b>${esc(m.n)}</b><em>${this.f(v)}</em><span>${esc(m.s)}</span>${m.fuel ? '' : `<small>${pct(v / this.total)}</small>`}<u style="--w:${v / max * 100}%;--c:${m.c}"></u></button></li>` }
  /** 用料表：key 決定單位，超過 n 種的收成一行 */
  rows(o, key = this.key, n = 7) {
    const L = sorted(o), a = L.length > n + 1 ? L.slice(0, n) : L, b = L.slice(a.length), max = L[0]?.[1] ?? 1
    return `<ul class="use">${a.map(([k, v]) => `<li>${this.sw(k)}<b>${esc(MAT[k].n)}</b><em>${amount(key, v)}</em><u style="--w:${v / max * 100}%;--c:${MAT[k].c}"></u></li>`).join('')}</ul>${b.length ? `<p class="etc">還有${b.map(([k, v]) => `${esc(MAT[k].n)} ${amount(key, v)}`).join('、')}。</p>` : ''}`
  }
  raw() { const el = {}; for (const k of this.list) for (const [n, q] of (this.B.ore && MAT[k].ore) || MAT[k].el) el[n] = (el[n] ?? 0) + q * this.all[k]; return Object.entries(el).filter(e => !/（底帶）|超導層|薄鋼帶|其他|底膜|薄膜|煉鋁放出/.test(e[0])).sort((a, b) => b[1] - a[1]).slice(0, 10) }
  panel(k) { return k ? this.one(k) : this.index() }
  index() {
    const B = this.B, max = this.all[this.list[0]], R = this.raw()
    return `<button class="back" data-mat="-">‹ 全船總覽</button><h2>${B.head}</h2><p>${B.intro}</p>${this.bar(this.all)}
      <p class="note">畫面裡的方塊，是把每一種材料各堆成一大塊。${B.cube > 1 ? `照真實比例會小到看不見，所以邊長放大了 ${B.cube.toLocaleString('en-US')} 倍。` : '大小跟船用同一個比例。'}</p>
      <h3>船身材料 <small>${B.big}，${this.list.length} 種</small></h3><ol class="mt">${this.list.map(k => this.btn(k, max)).join('')}</ol>
      <h3>${this.key === 'changdu' ? '燃料' : '燃料與天體'} <small>不算在船身裡</small></h3><ol class="mt">${this.fuel.map(k => this.btn(k, Math.max(...this.fuel.map(q => this.all[q])))).join('')}</ol>
      <button class="how2" data-build=""><b>看每一步用掉多少</b><span>${this.STAGES.length} 個建造階段，每一步都列出用料</span></button>
      <h3>最難湊的</h3>${B.hard.map(([t, d, q]) => `<p>${q ? `<button class="lk" data-mat="${q}">${t}</button>` : `<b>${t}</b>`}　${d}</p>`).join('')}
      <h3>${B.ore ? '要挖多少原料' : '拆成原子來看'} <small>${B.ore ? '礦石比成品重，剩下的是渣' : '母機和分離器只認得元素'}</small></h3><ul class="use">${R.map(([n, v]) => `<li><i style="--c:#8a857c"></i><b>${esc(n)}</b><em>${this.f(v)}</em><u style="--w:${v / R[0][1] * 100}%;--c:#8a857c"></u></li>`).join('')}</ul>
      <p class="note">重量依船的尺寸和各段用途推算，全部加起來等於設定的總重。這是科幻設定，沒有真實工程依據。</p>`
  }
  one(k) {
    const B = this.B, m = MAT[k], v = this.all[k], L = m.fuel ? this.fuel : this.list, i = L.indexOf(k), a = L[(i - 1 + L.length) % L.length], b = L[(i + 1) % L.length], r = B.ref[k], s = m.rho && this.side(k) / B.cube * UNIT[this.key]
    const by = this.IDS.map(c => [c, this.use[c][k] ?? 0]).filter(q => q[1] > 0).sort((p, q) => q[1] - p[1]), when = this.stages.map((o, n) => [n, o[k] ?? 0]).filter(q => q[1] > 0), rec = (B.ore && m.ore) || m.el, len = x => x >= 1e3 ? `${(+(x / 1e3).toPrecision(2)).toLocaleString('en-US')} 公里` : `${+x.toPrecision(2)} 公尺`
    const kg = q => q >= .001 ? `${(+(q * 1000).toPrecision(3)).toLocaleString('en-US')} 公斤` : '一點點', x = r && v / r[1]
    const st = [['全船用量', this.f(v)], ...(m.fuel ? [] : [['占船身', pct(v / this.total)]]), ...(s ? [[m.liq || m.fuel ? '壓成液體堆成方塊' : '堆成方塊', `邊長 ${len(s)}`]] : []), ...(r && x > .05 ? [[r[0], `${(+x.toPrecision(2)).toLocaleString('en-US')} 倍`]] : [])]
    return `<button class="back" data-mat="">‹ 所有材料</button><h2>${esc(m.n)}</h2><div class="role">${esc(m.s)}</div><p>${esc(m.w)}</p>${this.stats(st)}
      <h3>從哪裡來</h3><p>${esc(B.src[k])}</p>
      ${rec ? `<h3>做 1 公噸要用掉</h3><ul class="use">${rec.map(([n, q]) => `<li><i style="--c:${m.c}"></i><b>${esc(n)}</b><em>${kg(q)}</em><u style="--w:${q / Math.max(...rec.map(e => e[1])) * 100}%;--c:${m.c}"></u></li>`).join('')}</ul>` : ''}
      <h3>${m.fuel ? '怎麼弄到手' : '製作步驟'}</h3><ol class="mk">${m.mk.map(([t, d]) => `<li><b>${esc(t)}</b><span>${esc(d)}</span></li>`).join('')}</ol>
      <h3>用在哪裡 <small>點一下進去看</small></h3><ol class="mt by">${by.map(([c, q]) => `<li><button data-mod="${c}"><b>${esc(this.name(c))}</b><em>${this.f(q)}</em><u style="--w:${q / by[0][1] * 100}%;--c:${m.c}"></u></button></li>`).join('')}</ol>
      <h3>什麼時候用掉 <small>點一下看那個階段</small></h3><ol class="mt by">${when.map(([n, q]) => `<li><button data-bat="${n}"><b>${n + 1}. ${esc(this.STAGES[n].n)}</b><em>${this.f(q)}</em><u style="--w:${q / Math.max(...when.map(e => e[1])) * 100}%;--c:${m.c}"></u></button></li>`).join('')}</ol>
      <div class="nav"><button data-mat="${a}">上一種<br><b>${esc(MAT[a].n)}</b></button><button data-mat="${b}">下一種<br><b>${esc(MAT[b].n)}</b></button></div>`
  }
  /** 建造：全船某個階段用掉的材料，加上累計 */
  stage(i) {
    const o = this.stages[i], t = mass(o), done = this.stages.slice(0, i + 1).reduce((s, q) => s + mass(q), 0), note = STNOTE[this.key][i], f = Object.keys(o).filter(k => MAT[k].fuel)
    return `<h3>這一階段用掉 <small>${t ? this.f(t) : ''}</small></h3>${Object.keys(o).length ? this.rows(o) : ''}${note ? `<p>${note}</p>` : ''}${f.length ? `<p class="etc">${f.map(k => MAT[k].n).join('、')}不算在船身重量裡。</p>` : ''}<div class="cum"><span>船身累計</span><b>${this.f(done || 0)}</b><em>${pct(done / this.total) === '不到 0.1%' && !done ? '0%' : pct(done / this.total)}</em><u style="--w:${done / this.total * 100}%"></u></div>`
  }
  unit(c) { return c === 'R08' ? 'beiming' : c[0] === 'R' ? 'bot' : this.key }
  /** 建造：某一段（或某台機器）的第 i 步 */
  step(c, i) { const o = step(c, i), n = NOTE[`${c}.${i}`]; return `<div class="su"><h4>這一步用掉</h4>${Object.keys(o).length ? this.rows(o, this.unit(c), 6) : ''}${n ? `<p class="etc">${n}</p>` : ''}</div>` }
  /** 整段的合計 */
  sum(c, full) {
    if (!USE[c]) return ''; const o = whole(c), t = mass(o), u = this.unit(c), smp = c === 'K12' || c === 'N12'
    return `<h3>${c[0] === 'R' ? '做一台要用的材料' : '要用的材料'} <small>合計 ${amount(u, t)}</small></h3>${this.bar(o)}${this.rows(o, u, full ? 99 : 5)}${smp ? '<p class="etc">這是從船上切下來的一片樣本，材料已經算在其他艙段裡。</p>' : ''}`
  }
}
