// 能源演變：零件和模型對得上、數字和船的設定一致、簡單的長度檢查
import fs from 'node:fs'; import { GEN, METRIC, TAG, fmt } from '../src/energy-data.js'
const man = JSON.parse(fs.readFileSync(new URL('../public/models/manifest.json', import.meta.url))); let bad = 0; const say = (...a) => { bad++; console.log(' ', ...a) }
for (const g of GEN) {
  const m = man[g.code]; if (!m) { say(g.id, '沒有模型'); continue }
  if (g.parts) { const a = new Set(g.parts.map(p => p.id)), b = new Set(m.parts); for (const x of b) if (!a.has(x)) say(g.id, '缺說明', x); for (const x of a) if (!b.has(x)) say(g.id, '模型沒有', x); for (const p of g.parts) if (p.desc.length < 20 || p.desc.length > 130 || p.role.length > 24) say(g.id, p.id, '長度', p.role.length, p.desc.length) } else if (!g.ship) say(g.id, '沒有零件')
  for (const q of METRIC) { const v = q.get(g); if (!(v >= q.lo && v <= q.hi)) say(g.id, q.id, '超出圖的範圍', v) } if (!TAG[g.tag]) say(g.id, '狀態')
  if (process.argv.includes('-v')) console.log(g.name.padEnd(6, '　'), METRIC.map(q => fmt[q.id](q.get(g))).join('　'))
}
const seen = {}; for (const g of GEN) for (const [k, v] of Object.entries(man[g.code].materials)) { const s = JSON.stringify(v); if ((seen[k] ??= [s, g.code])[0] !== s) say(g.code, '材質撞名', k, seen[k][1]) }
const c2 = 8.988e16, near = (a, b, t, n) => Math.abs(a / b - 1) > t && say(n, a, b), G = id => GEN.find(g => g.id === id)
near(G('hole').J, .3 * c2, .02, '黑洞 30%'); near(G('neutron').J, .2 * c2, .02, '中子星 20%'); near(G('anti').J, c2, .02, '反物質'); near(G('ion').J, .5 * (4e4) ** 2, .02, '離子動能'); near(G('hole').W, 3.7e6 * .3 * c2, .05, '北冥號功率')
console.log(`能源檢查：${GEN.length} 代，問題 ${bad}`); process.exit(bad ? 1 : 0)
