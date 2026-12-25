// 目前看的是哪一艘船。網址 ?ship=beiming 是北冥號，其餘是長渡號；深層連結 (#K04、#build-M10) 會自己認船。
import * as A from './ship-a.js'
import * as B from './ship-b.js'
import * as PA from './build-plan.js'
import * as PB from './build-plan-b.js'
const h = location.hash.match(/^#(?:build-)?([A-Z])\d\d/)?.[1], q = new URLSearchParams(location.search)
const KEY = h ? (/[KE]/.test(h) ? 'beiming' : 'changdu') : q.get('ship') === 'beiming' ? 'beiming' : 'changdu'
if ((q.get('ship') === 'beiming') !== (KEY === 'beiming')) { KEY === 'beiming' ? q.set('ship', KEY) : q.delete('ship'); const s = q.toString(); history.replaceState(null, '', location.pathname + (s ? '?' + s : '') + location.hash) }
const [C, P, O] = KEY === 'beiming' ? [B, PB, A] : [A, PA, B]
export const { MODULES, SIL, HERO, FLOWS, TUNE, CFG } = C, { STAGES, STEPS } = P, OTHER = O.CFG
export const SHIPS = [A.CFG, B.CFG]
