// 把 build/*.glb 量化＋meshopt 壓縮到 public/models，並產生 manifest.json。 node scripts/pack.mjs [M04 D04 ...]
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'
import { NodeIO, Logger } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { meshopt, weld } from '@gltf-transform/functions'; import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer'
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), B = path.join(root, 'build'), O = path.join(root, 'web/public/models')
await MeshoptEncoder.ready; await MeshoptDecoder.ready
const io = new NodeIO().setLogger(new Logger(Logger.Verbosity.ERROR)).registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder })
const want = process.argv.slice(2), mf = path.join(O, 'manifest.json'); fs.mkdirSync(O, { recursive: true })
const man = fs.existsSync(mf) ? JSON.parse(fs.readFileSync(mf, 'utf8')) : {}
for (const f of fs.readdirSync(B).filter(f => f.endsWith('.meta.json'))) {
  const code = f.slice(0, 3); if (want.length && !want.includes(code)) continue
  const meta = JSON.parse(fs.readFileSync(path.join(B, f), 'utf8')); meta.files = {}
  for (const g of ['ext', 'int', 'all']) {
    const src = path.join(B, `${code}_${g}.glb`); if (!meta[g] || !fs.existsSync(src)) continue
    const doc = await io.read(src); doc.setLogger(new Logger(Logger.Verbosity.ERROR)); doc.getRoot().listAnimations().forEach(a => a.dispose())
    for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()) {
      const uv = p.getAttribute('TEXCOORD_0'); if (!uv) continue
      const a = uv.getArray(); let u0 = Infinity, v0 = Infinity
      for (let i = 0; i < a.length; i += 2) { if (a[i] < u0) u0 = a[i]; if (a[i + 1] < v0) v0 = a[i + 1] }
      u0 = Math.floor(u0); v0 = Math.floor(v0); for (let i = 0; i < a.length; i += 2) { a[i] = Math.round((a[i] - u0) * 2048) / 2048; a[i + 1] = Math.round((a[i + 1] - v0) * 2048) / 2048 } uv.setArray(a)
    }
    await doc.transform(weld(), meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 16, quantizeNormal: 8, quantizeTexcoord: 14 }))
    const out = path.join(O, `${code}_${g}.glb`); await io.write(out, doc); const e = { size: fs.statSync(out).size }
    const ib = path.join(B, `${code}_${g}.inst.bin`), ob = path.join(O, `${code}_${g}.inst.bin`)
    if (fs.existsSync(ib)) { fs.copyFileSync(ib, ob); e.inst = fs.statSync(ob).size } else if (fs.existsSync(ob)) fs.rmSync(ob)
    e.v = Math.round(fs.statSync(src).mtimeMs).toString(36); meta.files[g] = e
    console.log(code, g, (fs.statSync(src).size / 1e6).toFixed(1), '->', (e.size / 1e6).toFixed(2), 'MB', e.inst ? `inst ${(e.inst / 1e6).toFixed(2)} MB` : '')
  }
  for (const d of Object.values(meta.materials ?? {})) if (/^[MDKEYNFRZ]\d\d/.test(d.tex ?? '')) d.maps = ['c', 'n', 'r', 'e'].filter(k => fs.existsSync(path.join(root, 'web/public/tex', `${d.tex}_${k}.jpg`))).join('')
  man[code] = meta
}
fs.writeFileSync(mf, JSON.stringify(man)); console.log('manifest', Object.keys(man).sort().join(' '))
