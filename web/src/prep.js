import { tickNext } from './materials.js'
/** 模型第一次上場前先把貼圖、頂點、著色器都準備好，打開時就不會停住 */
export async function prep(o, stage, mats, tex = true, bg = false) {
  const n = o.objs.length; if (o.prepped === n && (o.texed === n || !tex)) return; const M = new Set(); for (const q of o.objs) for (const m of q.meshes) M.add(m.material)
  const next = bg ? async () => { do await tickNext(); while (mats.hold?.()) } : tickNext      // 背景準備時，使用者一動就先停
  if (tex) await mats.settle(M, bg); if (bg) await next(); await stage.upload(o.objs.flatMap(q => q.proxies), next); if (bg) await next(); await stage.compile().catch(() => { }); o.prepped = n; if (tex) o.texed = n
}
