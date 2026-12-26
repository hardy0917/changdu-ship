// 檢查「動手玩」的資料：零件代號存在、液體種類存在、容器輪廓正確
import fs from 'node:fs'
import { PLAY, LIQ, shape } from '../src/play-data.js'
const man = JSON.parse(fs.readFileSync(new URL('../public/models/manifest.json', import.meta.url))); let bad = 0; const say = (...a) => { bad++; console.log('✗', ...a) }
for (const k in PLAY) { const [c, p] = k.split('.'), q = PLAY[k]; if (!man[c]?.parts.includes(p)) say('沒有這個零件', k); if (q.kind === 'liquid' && !LIQ[q.liq]) say('沒有這種液體', k); if (!q.name || !q.text) say('少了說明', k); if (['orbit', 'plasma', 'sail'].includes(q.kind)) continue; if (!['liquid', 'grain'].includes(q.kind)) say('沒有這種玩法', k); const s = shape(q.shape, q.big); for (let i = 1; i < s.prof.length; i++) if (s.prof[i][0] < s.prof[i - 1][0] - 1e-9) say('輪廓倒退', k); if (q.baf && !s.baf.length) say('有隔板按鈕但容器沒有隔板', k) }
console.log(bad ? `${bad} 個問題` : `✓ 動手玩：${Object.keys(PLAY).length} 樣都對得上`); process.exit(bad ? 1 : 0)
