// 比例尺：把三艘船和真實的東西排在同一條對數尺上，拉滑桿一路放大。單位是公里。
import * as A from './ship-a.js'
import * as B from './ship-b.js'
import * as C from './ship-c.js'

const AU = 1.496e8, LY = 9.461e12, TAU = Math.PI * 2
const LIST = [
  { n: '台北 101', s: .508, t: '508 公尺', d: '從這裡開始。它有 101 層樓，搭電梯到觀景台要 37 秒。', f: tower, a: .28 },
  { n: '長渡號', s: 50, t: '50 km', d: '第一艘船。船身等於把一百座台北 101 橫著接起來，載 62 萬人。', f: c => ship(c, A), a: .2375, key: 'changdu' },
  { n: '台灣', s: 394, t: '南北 394 km', d: '長渡號放在台灣上面，大約從台北車站到新竹湖口。', f: taiwan, a: 1 },
  { n: '地球', s: 12742, t: '直徑 12,742 km', d: '地球的寬度可以排下 32 個台灣。', f: earth, a: 1 },
  { n: '北冥號', s: 75000, t: '75,000 km', d: '第二艘船。長度將近六顆地球，載 1,200 億人。', f: c => ship(c, B), a: .1528, key: 'beiming' },
  { n: '木星', s: 142984, t: '直徑 142,984 km', d: '太陽系最大的行星。北冥號的長度是它直徑的一半多一點。', f: jupiter, a: 1 },
  { n: '太陽', s: 1.3927e6, t: '直徑 139 萬 km', d: '可以橫著排下 109 顆地球。', f: sun, a: 1 },
  { n: '地球軌道', s: 2 * AU, t: '直徑 3 億 km（2 AU）', d: '地球繞太陽一圈的寬度，光要走將近 17 分鐘。圖南號的每一座環世界都跟它一樣大。', f: orbitE, a: 1 },
  { n: '海王星軌道', s: 60.14 * AU, t: '直徑 90 億 km（60 AU）', d: '太陽系行星的最外圈。光穿過去要八個多小時。', f: orbitN, a: 1 },
  { n: '圖南號', s: 150 * AU, t: '225 億 km（150 AU）', d: '第三艘船。長度是海王星軌道的 2.5 倍，等於三十萬艘北冥號頭尾相接。', f: c => ship(c, C), a: .2162, key: 'tunan' },
  { n: '太陽到比鄰星', s: 4.24 * LY, t: '4.24 光年', d: '離我們最近的恆星。中間可以排下將近 1,800 艘圖南號，所以再大的船放進星空，還是很小。', f: proxima, a: .3 },
  { n: '蟹狀星雲', s: 11 * LY, t: '寬約 11 光年', d: '圖南號就是在這裡蓋出來的，材料全部來自這片爆炸後的塵埃。', f: crab, a: .72 },
  { n: '銀河系', s: 1e5 * LY, t: '寬約 10 萬光年', d: '圖南號加速到 1,000 km/s 以後，要三千萬年才能橫越銀河系。所以救援靠的是跑得更快的彈射船。', f: galaxy, a: .5 }
]
// 由左到右排，每樣東西的左緣貼著前一樣的右緣
{ let x = 0; for (const o of LIST) { o.x = x + o.s * .12; x = o.x + o.s; o.r = x } }
const LG = LIST.map(o => Math.log10(o.s)), N = LIST.length, K = k => (k - LG[0]) / (LG[N - 1] - LG[0])
const rng = s => () => (s = (s * 16807) % 2147483647) / 2147483647
const fmtN = v => v >= 1e8 ? `${+(v / 1e8).toPrecision(2)} 億` : v >= 1e4 ? `${+(v / 1e4).toPrecision(2)} 萬` : v >= 100 ? Math.round(v).toLocaleString('en-US') : String(+v.toPrecision(2))
const fmt = km => km < 1 ? `${Math.round(km * 1000)} 公尺` : km < 1e4 ? `${+km.toPrecision(3)} km` : km < .2 * AU ? `${fmtN(km)} km` : km < .2 * LY ? `${+(km / AU).toPrecision(3)} AU` : `${km / LY >= 1e4 ? fmtN(km / LY) : +(km / LY).toPrecision(3)} 光年`

export class Ruler {
  constructor(el, key, cb) {
    this.el = el; this.cv = el.querySelector('canvas'); this.c = this.cv.getContext('2d'); this.cb = cb; this.i = Math.max(0, LIST.findIndex(o => o.key === key)); this.k = this.g = LG[this.i]
    const r = this.r = el.querySelector('#rr'); r.addEventListener('input', () => { this.g = LG[0] + +r.value * (LG[N - 1] - LG[0]); this.pick() }); el.querySelector('#rprev').onclick = () => this.to(this.i - 1); el.querySelector('#rnext').onclick = () => this.to(this.i + 1)
    r.style.setProperty('--ticks', LG.map(l => `radial-gradient(circle at ${(K(l) * 100).toFixed(2)}% 50%,#fff 0 2px,#0000 2.6px)`).join())
    this.cv.addEventListener('wheel', e => { e.preventDefault(); this.g = Math.min(LG[N - 1], Math.max(LG[0], this.g + e.deltaY * .0016)); this.pick() }, { passive: false })
    this.cv.addEventListener('click', e => { const h = this.hit?.find(h => e.offsetX > h.x0 && e.offsetX < h.x1 && e.offsetY > h.y0 && e.offsetY < h.y1); if (h) this.to(h.i) })
  }
  open() { this.k = this.g = LG[this.i]; this.dirty = true }
  to(i) { this.i = Math.max(0, Math.min(N - 1, i)); this.g = LG[this.i]; this.cb() }
  pick() { let b = 0; LG.forEach((l, i) => { if (Math.abs(l - this.g) < Math.abs(LG[b] - this.g)) b = i }); if (b !== this.i) { this.i = b; this.cb() } }
  panel() {
    const o = LIST[this.i], q = LIST[this.i - 1], u = LIST[this.i + 1]
    return `<button class="back" data-ruler>‹ 回到 3D</button><h2>${o.n}</h2><p class="tag">${o.t}</p><p>${o.d}</p>${q ? `<div class="st"><div><b>${fmtN(o.s / q.s)} 倍</b><span>比${q.n}大</span></div>${u ? `<div><b>${fmtN(u.s / o.s)} 倍</b><span>${u.n}比它大</span></div>` : ''}</div>` : ''}
    <h3>由小到大 <small>點一下跳過去</small></h3><ol class="pl">${LIST.map((p, i) => `<li><button data-rk="${i}" class="${i === this.i ? 'on' : ''}"><i>${i + 1}</i><b>${p.n}</b><span>${p.t}</span></button></li>`).join('')}</ol><p class="note">圖案的寬度都照真實比例畫。行星、恆星和星雲的長相是示意圖。</p>`
  }
  draw(dt) {
    const c = this.c, D = Math.min(2, devicePixelRatio || 1), W = this.cv.clientWidth, H = this.cv.clientHeight; if (this.cv.width !== Math.round(W * D) || this.cv.height !== Math.round(H * D)) { this.cv.width = Math.round(W * D); this.cv.height = Math.round(H * D) }
    const d = this.g - this.k; this.k += Math.abs(d) < 1e-4 ? d : d * (1 - Math.exp(-dt * 3.2)); if (document.activeElement !== this.r || Math.abs(d) < .001) this.r.value = K(this.g); this.r.style.setProperty('--v', `${K(this.k) * 100}%`)
    c.setTransform(D, 0, 0, D, 0, 0); c.fillStyle = '#05070a'; c.fillRect(0, 0, W, H); const R = rng(9); c.fillStyle = '#fff'; for (let i = 0; i < 170; i++) { c.globalAlpha = .12 + .4 * R(); const s = R() * 1.3 + .3; c.fillRect(R() * W, R() * H, s, s) } c.globalAlpha = 1
    let i = 0; while (i < N - 2 && this.k > LG[i + 1]) i++; const w = (this.k - LG[i]) / (LG[i + 1] - LG[i]), e = w * w * (3 - 2 * w), S = 10 ** this.k, a = LIST[i], b = LIST[i + 1], edge = Math.exp(Math.log(a.r) * (1 - w) + Math.log(b.r) * w), asp = a.a * (1 - e) + b.a * e
    const px = Math.min(W * .56, (H - 250) / Math.max(asp, .2) * .86) / S, x1 = Math.min(W * .84, W / 2 + S * px * .72), base = Math.max(H * .62, Math.min(H - 150, 90 + (H - 240) / 2 + S * px * asp / 2 + 20)), X = v => x1 + (v - edge) * px
    c.strokeStyle = '#ffffff30'; c.lineWidth = 1; c.beginPath(); c.moveTo(0, base + .5); c.lineTo(W, base + .5); c.stroke(); this.hit = []; const lab = []
    LIST.forEach((o, n) => {
      const L = o.s * px, x = X(o.x), h = L * o.a; if (L < .7 || x > W + 4 || x + L < -4) return; const fade = Math.min(1, (L - .7) / 3) * Math.max(0, Math.min(1, 1 - (L / W - 3) / 5)); if (fade <= 0) return
      c.save(); c.globalAlpha = fade; c.beginPath(); c.rect(-10, -10, W + 20, base + 10); c.clip(); c.translate(x, base - h); c.scale(L, L); o.f(c, L, dt); c.restore()
      this.hit.push({ i: n, x0: Math.min(x, x + L / 2 - 14), x1: Math.max(x + L, x + L / 2 + 14), y0: base - h - 34, y1: base + 40 }); lab.push({ o, n, x: Math.max(60, Math.min(W - 70, x + L / 2)), L, y: base - h, fade })
    })
    c.textAlign = 'center'; let last = 1e9; for (const l of lab.reverse()) { if (l.L > W * 2.4) continue; const big = l.n === this.i, k = big ? 1 : Math.min(1, l.fade); c.font = `${big ? 700 : 500} ${big ? 19 : 14}px "Noto Sans TC","Microsoft JhengHei",sans-serif`; const w2 = c.measureText(l.o.n).width / 2 + 8; if (l.x + w2 > last) continue; last = l.x - w2; c.globalAlpha = k; c.fillStyle = l.o.key ? '#ff8a57' : '#fff'; c.fillText(l.o.n, l.x, base + 28); if (l.L > 90) { c.font = '500 13px Barlow,"Noto Sans TC",sans-serif'; c.globalAlpha = k * .75; c.fillStyle = '#fff'; c.fillText(l.o.t, l.x, base + 48) } } c.globalAlpha = 1
    // 比例線：畫面上固定大約 160 px
    const raw = 160 / px, km = raw < .2 * AU ? raw : raw < .2 * LY ? raw / AU : raw / LY, p10 = 10 ** Math.floor(Math.log10(km)), nice = [1, 2, 5, 10].map(q => q * p10).filter(q => q <= km * 1.001).pop() ?? p10, u = raw < .2 * AU ? 1 : raw < .2 * LY ? AU : LY, len = nice * u * px, bx = 28, by = base + 78
    c.strokeStyle = '#fff'; c.lineWidth = 2; c.beginPath(); c.moveTo(bx, by - 5); c.lineTo(bx, by); c.lineTo(bx + len, by); c.lineTo(bx + len, by - 5); c.stroke(); c.textAlign = 'left'; c.fillStyle = '#fff'; c.font = '600 14px Barlow,"Noto Sans TC",sans-serif'; c.fillText(fmt(nice * u), bx + len + 10, by + 3)
    const out = `畫面寬 ${fmt(W / px)}`, el = this.el.querySelector('#rout'); if (el.textContent !== out) el.textContent = out
  }
}

// ---------------------------------------------------------------- 圖案：都畫在寬 1、高 a 的格子裡
const circ = (c, x, y, r) => { c.beginPath(); c.arc(x, y, r, 0, TAU) }
function poly(c, P) { c.beginPath(); P.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath() }
/** 船的側面照片 (船頭朝右)，黑底直接加上去；還沒載好先畫剪影 */
function ship(c, S) {
  const M = S.MODULES.filter(m => m.id !== S.CFG.axis), a = LIST.find(o => o.key === S.CFG.key).a, im = IM[S.CFG.key] ??= Object.assign(new Image(), { src: `${import.meta.env.BASE_URL}thumbs/side-${S.CFG.key}.jpg` }); if (im.complete && im.naturalWidth) { c.globalCompositeOperation = 'lighter'; c.drawImage(im, 0, 0, 1, a); c.globalCompositeOperation = 'source-over'; return }
  c.translate(.5, a / 2); c.scale(1 / 500, 1 / 500)
  const g = c.createLinearGradient(0, -50, 0, 50); g.addColorStop(0, '#f6f4ee'); g.addColorStop(.55, '#a9afb6'); g.addColorStop(1, '#3c434c')
  for (const m of M) { const q = P2[m.id] ??= new Path2D(S.SIL[m.id]); c.save(); c.translate(m.x, 0); c.fillStyle = g; c.fill(q); c.restore() }
}
const P2 = {}, IM = {}
function tower(c) {      // 508 公尺高，寬度方向以高為 1
  c.translate(.5, 0); c.fillStyle = '#7fb6ad'; c.scale(.28, .28); poly(c, [[-.13, 1], [-.1, .74], [.1, .74], [.13, 1]]); c.fill(); for (let i = 0; i < 8; i++) { const y = .74 - i * .066; c.fillStyle = i % 2 ? '#6aa69c' : '#86c2b7'; poly(c, [[-.082, y], [-.105, y - .066], [.105, y - .066], [.082, y]]); c.fill() } c.fillStyle = '#9ed2c8'; c.fillRect(-.05, .15, .1, .065); c.fillRect(-.028, .1, .056, .05); c.fillRect(-.008, 0, .016, .1)
}
const TW = [[121.55, 25.29], [121.73, 25.15], [121.95, 25.02], [121.83, 24.85], [121.87, 24.6], [121.65, 24.2], [121.6, 23.9], [121.45, 23.3], [121.2, 22.8], [120.95, 22.55], [120.88, 22.1], [120.84, 21.91], [120.72, 21.95], [120.68, 22.2], [120.45, 22.48], [120.27, 22.6], [120.08, 23.0], [120.1, 23.4], [120.16, 23.75], [120.4, 24.1], [120.6, 24.45], [120.85, 24.75], [121.02, 25.02], [121.3, 25.13], [121.42, 25.2]]
function taiwan(c) { const P = TW.map(([x, y]) => [.5 + (x - 120.95) * .913 / 3.55, (25.35 - y) / 3.55 * 1.0 + .02]); const g = c.createLinearGradient(.3, 0, .75, 0); g.addColorStop(0, '#9dbb6c'); g.addColorStop(.55, '#4d7d3e'); g.addColorStop(1, '#3a6a4a'); c.fillStyle = g; poly(c, P); c.fill() }
function ball(c, stops) { const g = c.createRadialGradient(.34, .3, .03, .5, .5, .53); stops.forEach(([k, v]) => g.addColorStop(k, v)); c.fillStyle = g; circ(c, .5, .5, .5); c.fill() }
function earth(c) {
  ball(c, [[0, '#8fd0ff'], [.45, '#2a75c4'], [.85, '#123a72'], [1, '#081a38']]); c.save(); circ(c, .5, .5, .497); c.clip(); c.fillStyle = '#6c9a56'; for (const P of [[[.2, .16], [.42, .1], [.62, .14], [.8, .22], [.86, .36], [.74, .44], [.66, .42], [.62, .53], [.55, .5], [.52, .4], [.4, .42], [.3, .36], [.24, .28]], [[.62, .68], [.74, .62], [.84, .68], [.82, .8], [.7, .8]], [[.12, .42], [.24, .4], [.32, .5], [.26, .66], [.2, .74], [.12, .6]]]) { poly(c, P); c.fill() } c.fillStyle = '#ffffff90'; for (const [x, y, w] of [[.3, .24, .3], [.6, .56, .28], [.36, .8, .36], [.7, .32, .2]]) { c.beginPath(); c.ellipse(x, y, w / 2, .018, -.12, 0, TAU); c.fill() } c.restore(); const g = c.createRadialGradient(.34, .3, .2, .5, .5, .5); g.addColorStop(.5, '#0000'); g.addColorStop(1, '#020814c0'); c.fillStyle = g; circ(c, .5, .5, .5); c.fill()
}
function jupiter(c) { c.save(); circ(c, .5, .5, .5); c.clip(); const B = ['#a58a72', '#d9c3a5', '#b07a52', '#ead9bd', '#c08a5e', '#e6d2b2', '#a86d48', '#d8c0a0', '#b99674', '#8f7864']; B.forEach((k, i) => { c.fillStyle = k; c.fillRect(0, i / 10, 1, .101) }); c.fillStyle = '#b4552f'; c.beginPath(); c.ellipse(.64, .66, .085, .045, 0, 0, TAU); c.fill(); c.restore(); const g = c.createRadialGradient(.34, .3, .1, .5, .5, .52); g.addColorStop(0, '#ffffff30'); g.addColorStop(.6, '#0000'); g.addColorStop(1, '#0a0502d0'); c.fillStyle = g; circ(c, .5, .5, .5); c.fill() }
function glow(c, x, y, r, col) { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, col); g.addColorStop(1, '#0000'); c.fillStyle = g; circ(c, x, y, r); c.fill() }
function sun(c) { glow(c, .5, .5, .72, '#ff9a3070'); ball(c, [[0, '#fffbe8'], [.5, '#ffd766'], [1, '#ff9420']]) }
/** 軌道圖：半徑以外圈為 .5 */
function orbits(c, L, R, max) { glow(c, .5, .5, .06, '#ffd98a'); c.lineWidth = 1.2 / L; R.forEach(([r, col, ph, dot]) => { const q = r / max / 2; c.strokeStyle = col; circ(c, .5, .5, q); c.stroke(); c.fillStyle = col; circ(c, .5 + q * Math.cos(ph), .5 + q * Math.sin(ph), dot / L); c.fill() }); c.fillStyle = '#fff4d0'; circ(c, .5, .5, 3 / L); c.fill() }
function orbitE(c, L) { orbits(c, L, [[.387, '#b9b2a6', 2, 2.5], [.723, '#e8c890', 4, 3.5], [1, '#5fb0ff', 5.4, 4.5]], 1) }
function orbitN(c, L) { orbits(c, L, [[1, '#5fb0ff', 1, 1.5], [1.52, '#e07a4a', 3, 1.5], [5.2, '#d8b48a', .6, 4], [9.58, '#e8d49a', 2.6, 4], [19.2, '#9fe0e4', 4.1, 3.5], [30.07, '#5b86ff', 5.5, 4]], 30.07) }
function proxima(c, L) { c.strokeStyle = '#ffffff70'; c.lineWidth = 1 / L; c.setLineDash([6 / L, 5 / L]); c.beginPath(); c.moveTo(0, .15); c.lineTo(1, .15); c.stroke(); c.setLineDash([]); glow(c, 0, .15, 22 / L, '#ffe08a'); glow(c, 1, .15, 18 / L, '#ff7a50'); c.fillStyle = '#fff'; circ(c, 0, .15, 2.4 / L); c.fill(); circ(c, 1, .15, 2 / L); c.fill() }
let CR = null, GX = null
function crab(c) {
  if (!CR) { CR = document.createElement('canvas'); CR.width = 700; CR.height = 504; const g = CR.getContext('2d'), R = rng(5); g.globalCompositeOperation = 'lighter'; const q = g.createRadialGradient(350, 250, 10, 350, 250, 300); q.addColorStop(0, '#5a8ed8b0'); q.addColorStop(.6, '#2a4a8a60'); q.addColorStop(1, '#0000'); g.fillStyle = q; g.fillRect(0, 0, 700, 504); for (let i = 0; i < 260; i++) { let a = R() * TAU, r = 200 * Math.sqrt(R()), x = 350 + r * 1.4 * Math.cos(a), y = 252 + r * Math.sin(a); a = R() * TAU; g.strokeStyle = ['#ff7a3a55', '#ffae5a44', '#c0503055', '#6ad0b044'][i % 4]; g.lineWidth = .8 + 2.4 * R(); g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 9; k++) { a += (R() - .5) * 2.2; x += Math.cos(a) * 9; y += Math.sin(a) * 7; g.lineTo(x, y) } g.stroke() } g.fillStyle = '#fff'; g.beginPath(); g.arc(350, 252, 2.4, 0, TAU); g.fill() }
  c.drawImage(CR, 0, 0, 1, .72)
}
function galaxy(c) {
  if (!GX) { GX = document.createElement('canvas'); GX.width = GX.height = 900; const g = GX.getContext('2d'), R = rng(3); g.globalCompositeOperation = 'lighter'; const q = g.createRadialGradient(450, 450, 0, 450, 450, 440); q.addColorStop(0, '#fff0c8'); q.addColorStop(.12, '#f0c98a90'); q.addColorStop(.4, '#5a6ea830'); q.addColorStop(1, '#0000'); g.fillStyle = q; g.fillRect(0, 0, 900, 900); for (let i = 0; i < 26000; i++) { const t = Math.sqrt(R()), r = 40 + 400 * t, w = (R() + R() + R() - 1.5) * .55, a = (i % 4) * TAU / 4 + 2.9 * Math.log(r / 40) + w; g.globalAlpha = .1 + .5 * R() * (1 - t * .6); g.fillStyle = R() < .04 ? '#ff8aa0' : R() < .5 ? '#a8c4ff' : '#ffe6c0'; const s = .6 + 1.7 * R() * R(); g.fillRect(450 + r * Math.cos(a), 450 + r * Math.sin(a), s, s) } }
  c.drawImage(GX, 0, 0, 1, .5)
}
