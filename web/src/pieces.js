// 把一個零件自動拆成可以拿起來的小塊：同一塊相連的面算一塊，太碎的黏到最近的大塊上。
import * as THREE from 'three'
const box = () => new Float64Array([1e9, 1e9, 1e9, -1e9, -1e9, -1e9]), grow = (b, x, y, z) => { if (x < b[0]) b[0] = x; if (y < b[1]) b[1] = y; if (z < b[2]) b[2] = z; if (x > b[3]) b[3] = x; if (y > b[4]) b[4] = y; if (z > b[5]) b[5] = z }
const diag = b => Math.hypot(b[3] - b[0], b[4] - b[1], b[5] - b[2]), mid = b => new THREE.Vector3((b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2)

export async function split(P, max, alive) {
  let t0 = performance.now(); const breathe = async () => { if (performance.now() - t0 > 9) { await new Promise(r => setTimeout(r)); t0 = performance.now() } return alive() }, atoms = [], only = P.objs.every(o => o.meshes.every(m => m.material.name === 'field')), v = new THREE.Vector3(), M = new THREE.Matrix4()
  for (const o of P.objs) for (const m of o.meshes) {
    if (m.material.name === 'field' && !only) continue; const g = m.geometry, a = g.attributes.position
    if (m.isInstancedMesh) { g.computeBoundingBox(); const B = g.boundingBox, st = m.count > 6000 ? Math.ceil(m.count / 6000) : 1; for (let i = 0; i < m.count; i += st) { m.getMatrixAt(i, M); const e = B.clone().applyMatrix4(M); atoms.push({ m, i, st, b: Float64Array.of(e.min.x, e.min.y, e.min.z, e.max.x, e.max.y, e.max.z) }) } if (!await breathe()) return null; continue }
    const n = a.count, pos = new Float32Array(n * 3), idx = g.index ? g.index.array : Uint32Array.from({ length: n }, (_, i) => i); m.updateMatrix(); g.computeBoundingBox(); const q0 = g.boundingBox.min, q1 = g.boundingBox.getSize(v), s = 16383 / Math.max(q1.x, q1.y, q1.z, 1e-9), ox = q0.x, oy = q0.y, oz = q0.z
    const par = new Int32Array(n), key = new Map(), find = i => { while (par[i] !== i) i = par[i] = par[par[i]]; return i }
    for (let i = 0; i < n; i++) { const x = a.getX(i), y = a.getY(i), z = a.getZ(i), k = (Math.round((x - ox) * s) * 16384 + Math.round((y - oy) * s)) * 16384 + Math.round((z - oz) * s); const j = key.get(k); if (j === undefined) { key.set(k, i); par[i] = i } else par[i] = j; v.set(x, y, z).applyMatrix4(m.matrix); pos[i * 3] = v.x; pos[i * 3 + 1] = v.y; pos[i * 3 + 2] = v.z; if (!(i & 8191) && !await breathe()) return null }
    for (let i = 0; i < idx.length; i += 3) { const x = find(idx[i]), y = find(idx[i + 1]), z = find(idx[i + 2]); if (y !== x) par[y] = x; const w = find(z); if (w !== find(x)) par[w] = find(x); if (!(i % 24576) && !await breathe()) return null }
    const by = new Map(); for (let i = 0; i < idx.length; i += 3) { const r = find(idx[i]); let c = by.get(r); if (!c) by.set(r, c = { m, tri: [], b: box(), pos }); c.tri.push(idx[i], idx[i + 1], idx[i + 2]); for (let k = 0; k < 3; k++) { const j = idx[i + k] * 3; grow(c.b, pos[j], pos[j + 1], pos[j + 2]) } if (!(i % 24576) && !await breathe()) return null } for (const c of by.values()) atoms.push(c)
  }
  if (!atoms.length) return null; for (const a of atoms) a.d = diag(a.b); let list = atoms
  const top = Math.max(...atoms.map(a => a.d)); if (atoms.filter(a => a.d > top * .2).length < 4) {      // 本來就是一整塊：沿著長度和圓周切開
    list = []; for (const a of atoms) { if (!a.tri || a.d < top * .3 || a.tri.length < 18) { list.push(a); continue }
      const c = mid(a.b), z = [a.b[3] - a.b[0], a.b[4] - a.b[1], a.b[5] - a.b[2]], ax = z.indexOf(Math.max(...z)), u = (ax + 1) % 3, w = (ax + 2) % 3, C = [c.x, c.y, c.z], L = z[ax] > 2.4 * Math.max(z[u], z[w]) ? 4 : z[ax] > 1.3 * Math.max(z[u], z[w]) ? 3 : 2, G = new Map()
      for (let i = 0; i < a.tri.length; i += 3) { const f = [0, 0, 0]; for (let k = 0; k < 3; k++) for (let q = 0; q < 3; q++) f[q] += a.pos[a.tri[i + k] * 3 + q] / 3; const s = Math.min(L - 1, Math.floor((f[ax] - a.b[ax]) / (z[ax] || 1) * L)), t = Math.floor((Math.atan2(f[w] - C[w], f[u] - C[u]) / Math.PI + 1) * 2) % 4, k = s * 4 + t; let e = G.get(k); if (!e) G.set(k, e = { m: a.m, tri: [], b: box(), pos: a.pos }); for (let q = 0; q < 3; q++) { const j = a.tri[i + q]; e.tri.push(j); grow(e.b, a.pos[j * 3], a.pos[j * 3 + 1], a.pos[j * 3 + 2]) } } for (const e of G.values()) { e.d = diag(e.b); list.push(e) } } }
  list.sort((a, b) => b.d - a.d); if (!await breathe()) return null
  const K = list.slice(0, max).filter(a => a.d > list[0].d * .015), pcs = K.map(a => ({ a: [a], b: a.b, c: mid(a.b), d: a.d }))
  for (let i = K.length; i < list.length; i++) { const a = list[i], c = mid(a.b); let best = 0, bd = 1e18; for (let k = 0; k < pcs.length; k++) { const b = pcs[k].b, x = Math.max(b[0] - c.x, 0, c.x - b[3]), y = Math.max(b[1] - c.y, 0, c.y - b[4]), z = Math.max(b[2] - c.z, 0, c.z - b[5]), D = Math.sqrt(x * x + y * y + z * z) + pcs[k].d * .03; if (D < bd) { bd = D; best = k } } pcs[best].a.push(a); if (!(i & 255) && !await breathe()) return null }
  const all = box(); for (const a of list) { grow(all, a.b[0], a.b[1], a.b[2]); grow(all, a.b[3], a.b[4], a.b[5]) } const C = mid(all), R = diag(all) / 2 || 1, root = new THREE.Group(); root.matrixAutoUpdate = false
  for (const p of pcs) {      // 每塊共用原本的頂點，只換三角形清單
    const g = p.g = new THREE.Group(); p.meshes = []; const by = new Map(); for (const a of p.a) { let l = by.get(a.m); if (!l) by.set(a.m, l = []); l.push(a) }
    for (const [m, L] of by) {
      let q; if (m.isInstancedMesh) { const N = L.reduce((s, a) => s + Math.min(a.st, m.count - a.i), 0); q = new THREE.InstancedMesh(m.geometry, m.material, N); let k = 0; for (const a of L) for (let j = a.i; j < Math.min(a.i + a.st, m.count); j++) { m.getMatrixAt(j, M); M.elements[12] -= p.c.x; M.elements[13] -= p.c.y; M.elements[14] -= p.c.z; q.setMatrixAt(k++, M) } q.computeBoundingSphere(); q.computeBoundingBox() }
      else { const G = new THREE.BufferGeometry(); for (const k in m.geometry.attributes) G.setAttribute(k, m.geometry.attributes[k]); let n = 0; for (const a of L) n += a.tri.length; const I = new Uint32Array(n); n = 0; const B = box(); for (const a of L) { I.set(a.tri, n); n += a.tri.length; for (const j of a.tri) grow(B, a.pos[j * 3], a.pos[j * 3 + 1], a.pos[j * 3 + 2]) } G.setIndex(new THREE.BufferAttribute(I, 1)); q = new THREE.Mesh(G, m.material); q.matrix.makeTranslation(-p.c.x, -p.c.y, -p.c.z).multiply(m.matrix); const inv = m.matrix.clone().invert(); G.boundingBox = new THREE.Box3(new THREE.Vector3(B[0], B[1], B[2]), new THREE.Vector3(B[3], B[4], B[5])).applyMatrix4(inv); G.boundingSphere = G.boundingBox.getBoundingSphere(new THREE.Sphere()); q.userData.own = true }
      q.matrixAutoUpdate = false; q.castShadow = m.castShadow; q.receiveShadow = m.receiveShadow; q.renderOrder = m.renderOrder; q.userData.p = p; g.add(q); p.meshes.push(q)
    }
    delete p.a; root.add(g); if (!await breathe()) return null
  }
  layout(pcs, C, R); return { root, pcs, C, R }
}
/** 算每塊拆開後要飄到哪裡：從中心往外，再互相推開 */
function layout(pcs, C, R) {
  const n = pcs.length, big = [...pcs].sort((a, b) => b.d - a.d), size = new THREE.Vector3(); { const b = box(); for (const p of pcs) { grow(b, p.c.x, p.c.y, p.c.z) } size.set(b[3] - b[0], b[4] - b[1], b[5] - b[2]) } const ax = size.x >= size.y && size.x >= size.z ? 0 : size.y >= size.z ? 1 : 2
  big.forEach((p, i) => { const d = p.c.clone().sub(C), l = d.length(); if (l < R * .1) { d.setComponent((ax + (n > 4 ? 0 : 1)) % 3, (i % 2 ? -1 : 1) * R * (.25 + .5 * Math.ceil(i / 2) / n)); d.y += R * .05 * (i % 3) } p.t = C.clone().addScaledVector(d, 1.55).addScaledVector(d.clone().normalize(), R * .28); p.r = Math.min(p.d / 2, R * .75) * .62; p.rank = i / n; const h = Math.sin(i * 91.7) * 43758.5, f = h - Math.floor(h); p.ax = new THREE.Vector3(f - .5, .5 - ((f * 7) % 1), (f * 13) % 1 - .5).normalize(); p.tw = Math.min(.35, .05 * R / p.d) })
  const u = new THREE.Vector3(); for (let k = 0; k < 60; k++) for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) { const a = pcs[i], b = pcs[j]; u.copy(a.t).sub(b.t); let l = u.length(); if (l < 1e-6) { u.set(.01, .02 * (i - j), .013); l = u.length() } const o = a.r + b.r - l; if (o <= 0) continue; u.multiplyScalar(o / l * .5); const w = b.d / (a.d + b.d); a.t.addScaledVector(u, 2 * w * .7); b.t.addScaledVector(u, -2 * (1 - w) * .7) }
  let m = 0; for (const p of pcs) m = Math.max(m, p.t.distanceTo(C) + p.d * .4); const k = Math.min(1, R * 2.1 / m); for (const p of pcs) p.t.sub(C).multiplyScalar(k).add(C)
}
export function dispose(s) { s?.root.traverse(q => { if (q.userData.own) { for (const k in q.geometry.attributes) q.geometry.deleteAttribute(k); q.geometry.dispose() } else if (q.isInstancedMesh) q.dispose() }) }
