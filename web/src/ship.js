// 目前看的是哪一艘船。網址 ?ship=beiming 是北冥號、?ship=tunan 是圖南號，其餘是長渡號；深層連結 (#K04、#build-M10、#bp-N05、#R01) 會自己認船。
import * as A from './ship-a.js'
import * as B from './ship-b.js'
import * as C from './ship-c.js'
import * as PA from './build-plan.js'
import * as PB from './build-plan-b.js'
import * as PC from './build-plan-c.js'
const ALL = { changdu: [A, PA], beiming: [B, PB], tunan: [C, PC] }
const h = location.hash.match(/^#(?:build-|bp-)?([A-Z])\d\d/)?.[1], q = new URLSearchParams(location.search), asked = ALL[q.get('ship')] ? q.get('ship') : 'changdu'
const KEY = h ? (/[KE]/.test(h) ? 'beiming' : /[NFR]/.test(h) ? 'tunan' : 'changdu') : asked
if (asked !== KEY) { KEY === 'changdu' ? q.delete('ship') : q.set('ship', KEY); const s = q.toString(); history.replaceState(null, '', location.pathname + (s ? '?' + s : '') + location.hash) }
const [S, P] = ALL[KEY]
export const { MODULES, SIL, HERO, FLOWS, TUNE, CFG } = S, { STAGES, STEPS } = P, BOTS = S.BOTS ?? []
export const SHIPS = [A.CFG, B.CFG, C.CFG], OTHERS = SHIPS.filter(s => s.key !== KEY)
