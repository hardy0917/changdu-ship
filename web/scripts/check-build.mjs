// 檢查建造步驟：每個零件都有歸屬、沒有寫錯的零件 id、每個艙段都排進全船階段
import fs from 'node:fs'; import * as A from '../src/build-plan.js'; import * as B from '../src/build-plan-b.js'; import * as C from '../src/build-plan-c.js'
let bad = 0; const err = m => { bad++; console.log('!', m) }
for (const { STAGES, STEPS } of [A, B, C]) {
for (const c in STEPS) { const ids = JSON.parse(fs.readFileSync(new URL(`../src/data/${c}.json`, import.meta.url))).parts.map(p => p.id), used = new Set(STEPS[c].flatMap(s => s.p.map(q => q.split(':')[0])))
  for (const i of ids) if (!used.has(i)) err(`${c} 漏掉 ${i}`); for (const u of used) if (!ids.includes(u)) err(`${c} 沒有零件 ${u}`)
  if (c !== 'M13' && c !== 'K12' && c !== 'N12' && c[0] !== 'R') STEPS[c].forEach((_, k) => { const n = STAGES.reduce((s, g) => s + (g.do ?? []).filter(d => d[0] === c && k >= d[1] && k < d[2]).length, 0); if (n !== 1) err(`${c} 第 ${k + 1} 步在全船階段出現 ${n} 次`) }) }
console.log(`建造檢查：${STAGES.length} 個階段、${Object.values(STEPS).flat().length} 個組裝步驟，問題 ${bad}`) } process.exit(bad ? 1 : 0)
