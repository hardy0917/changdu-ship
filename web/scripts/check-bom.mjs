// 檢查材料帳：步驟數一致、代號存在、加總等於設定的總重、配方加起來不少於 1
import { MAT, USE, BOM, NOTE, parse, whole, merge, mass, stageUse, sorted, amount } from '../src/bom.js'
import * as A from '../src/build-plan.js'; import * as B from '../src/build-plan-b.js'; import * as C from '../src/build-plan-c.js'
let bad = 0; const err = m => { bad++; console.log('!', m) }, v = process.argv.includes('-v')
const BOT = { R01: 1e5, R02: 180, R03: 2.5, R04: 9e6, R05: 9e5, R06: 6e4, R07: 300 }
for (const [key, P, re] of [['changdu', A, /^M/], ['beiming', B, /^K/], ['tunan', C, /^N/]]) {
  const Q = BOM[key], mods = Object.keys(P.STEPS).filter(c => re.test(c) && !['K12', 'N12'].includes(c)), list = [...mods, ...(mods.includes(Q.axis) ? [] : [Q.axis])]
  for (const c of Object.keys(P.STEPS)) { if (USE[c]?.length !== P.STEPS[c].length) err(`${c} 步數 ${USE[c]?.length} ≠ ${P.STEPS[c].length}`); (USE[c] ?? []).forEach((s, i) => { const o = parse(s); for (const k in o) if (!MAT[k]) err(`${c}.${i} 沒有材料 ${k}`); if (!Object.keys(o).length && !NOTE[`${c}.${i}`]) err(`${c}.${i} 沒寫用料也沒說明`); const left = s.replace(/(?:(?:n2|o2|h2|h3) |[a-z]{1,2})\d*\.?\d+/g, '').trim(); if (left) err(`${c}.${i} 看不懂「${left}」`) }) }
  const all = merge(...list.map(whole)), t = mass(all), st = P.STAGES.map(s => stageUse(key, s)), sum = merge(...st), keys = [...Q.order.split(' '), ...Q.fuel.split(' ')]
  if (Math.abs(t / Q.total - 1) > .005) err(`${key} 船身合計 ${t.toFixed(1)}，應為 ${Q.total}`)
  if (Math.abs(mass(sum) / t - 1) > 1e-6) err(`${key} 階段加總 ${mass(sum)} ≠ 艙段加總 ${t}`)
  for (const k in all) { if (!keys.includes(k)) err(`${key} 清單漏掉 ${k}`); if (!Q.src[k]) err(`${key} 沒寫 ${k} 從哪裡來`) } for (const k of keys) if (!all[k]) err(`${key} 清單有 ${k}，但沒有用到`)
  const el = {}; for (const k in all) for (const [n, q] of (Q.ore && MAT[k].ore) || MAT[k].el || []) el[n] = (el[n] ?? 0) + q * all[k]
  console.log(`${key}：船身 ${t.toFixed(1)}（設定 ${Q.total}）、${Object.keys(all).length} 種材料`); if (v) { console.log(' ', sorted(all).map(([k, x]) => `${k} ${x.toPrecision(3)}`).join('  ')); console.log('  原料', sorted(el).map(([k, x]) => `${k} ${x.toPrecision(3)}`).join('  ')); console.log('  各段', list.map(c => `${c} ${mass(whole(c)).toPrecision(4)}`).join('  ')); console.log('  各階段', st.map(s => mass(s).toPrecision(3)).join('  ')) }
}
for (const c in BOT) { const t = mass(whole(c)); if (Math.abs(t / BOT[c] - 1) > .005) err(`${c} 合計 ${t} 公斤，應為 ${BOT[c]}`) }
for (const k in MAT) for (const f of ['el', 'ore']) if (MAT[k][f]) { const s = MAT[k][f].reduce((a, b) => a + b[1], 0); if (f === 'el' ? Math.abs(s - 1) > .001 : s < .999) err(`${k} 的 ${f} 配方加起來是 ${s}`) }
console.log(`材料檢查：問題 ${bad}`); process.exit(bad ? 1 : 0)
