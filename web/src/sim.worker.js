// 液體與顆粒的物理計算（背景執行緒）。容器是一條輪廓線繞自己的 Y 軸轉一圈，液體用 PBF、顆粒用接觸＋摩擦。
let S = null
onmessage = ({ data: d }) => { if (d.init) init(d.init); else if (d.walls && S) S.sdf = table(d.walls.prof, d.walls.obs); else if (d.q && S) frame(d) }

/** 輪廓 → 2D 距離表：裡面為正，外面為負；obs = 隔板線段 [u0,r0,u1,r1,半厚] */
function table(prof, obs = []) {
  let a = 1e9, b = -1e9, R = 0; for (const [u, r] of prof) { a = Math.min(a, u); b = Math.max(b, u); R = Math.max(R, r) } const c = .02, m = .2, nu = Math.ceil((b - a + 2 * m) / c) + 1, nr = Math.ceil((R + m) / c) + 2, D = new Float32Array(nu * nr), u0 = a - m
  const seg = (x, y, p, q) => { const dx = q[0] - p[0], dy = q[1] - p[1], t = Math.max(0, Math.min(1, ((x - p[0]) * dx + (y - p[1]) * dy) / (dx * dx + dy * dy + 1e-12))); return Math.hypot(x - p[0] - dx * t, y - p[1] - dy * t) }
  for (let i = 0; i < nu; i++) for (let j = 0; j < nr; j++) {
    const x = u0 + i * c, y = j * c; let d = 1e9, w = false; for (let k = 0; k + 1 < prof.length; k++) { const p = prof[k], q = prof[k + 1]; d = Math.min(d, seg(x, y, p, q)); if ((p[0] <= x) !== (q[0] <= x) && y < p[1] + (x - p[0]) / (q[0] - p[0]) * (q[1] - p[1])) w = !w }
    d = w ? d : -d; for (const o of obs) d = Math.min(d, seg(x, y, [o[0], o[1]], [o[2], o[3]]) - o[4]); D[i * nr + j] = d
  }
  return { D, nu, nr, u0, c }
}
let gu = 0, gr = 0
function sd(T, u, r) {      // 雙線性取樣，順便給梯度
  let x = (u - T.u0) / T.c, y = r / T.c; x = x < 0 ? 0 : x > T.nu - 1.001 ? T.nu - 1.001 : x; y = y > T.nr - 1.001 ? T.nr - 1.001 : y; const i = x | 0, j = y | 0, f = x - i, g = y - j, k = i * T.nr + j, a = T.D[k], b = T.D[k + 1], c = T.D[k + T.nr], d = T.D[k + T.nr + 1]
  gu = (c - a) * (1 - g) + (d - b) * g; gr = (b - a) * (1 - f) + (d - c) * f; const l = Math.hypot(gu, gr) || 1; gu /= l; gr /= l; return (a * (1 - g) + b * g) * (1 - f) + (c * (1 - g) + d * g) * f
}
const mat = (q, o = new Float64Array(9)) => { const [x, y, z, w] = q; o[0] = 1 - 2 * (y * y + z * z); o[1] = 2 * (x * y - w * z); o[2] = 2 * (x * z + w * y); o[3] = 2 * (x * y + w * z); o[4] = 1 - 2 * (x * x + z * z); o[5] = 2 * (y * z - w * x); o[6] = 2 * (x * z - w * y); o[7] = 2 * (y * z + w * x); o[8] = 1 - 2 * (x * x + y * y); return o }

function init(o) {
  const T = table(o.prof, o.obs), liquid = o.kind === 'liquid', M = mat(o.q); let vol = 0; for (let k = 0; k + 1 < o.prof.length; k++) { const [a, r] = o.prof[k], [b, s] = o.prof[k + 1]; vol += Math.PI * (b - a) * (r * r + r * s + s * s) / 3 }
  const d = o.d ?? Math.cbrt(vol * o.fill / o.n), r0 = d / 2, B = o.bound, P = []
  // 從低處 (或指定的那一頭) 開始填
  const st = liquid ? d : d * 1.02; for (let y = -B; y < B; y += st) for (let x = -B; x < B; x += st) for (let z = -B; z < B; z += st) { const X = x + (Math.random() - .5) * d * .05, Z = z + (Math.random() - .5) * d * .05, lx = M[0] * X + M[3] * y + M[6] * Z, ly = M[1] * X + M[4] * y + M[7] * Z, lz = M[2] * X + M[5] * y + M[8] * Z; if (sd(T, ly, Math.hypot(lx, lz)) > r0 * 1.02) P.push([X, y, Z]) }
  const want = Math.min(P.length, Math.round(vol * o.fill / (d * d * d))); if (o.top) { const mid = o.neck ?? 0; P.sort((a, b) => (a[1] < mid) - (b[1] < mid) || a[1] - b[1]) } P.length = want
  const N = P.length, F = () => new Float32Array(N); S = { ...o, sdf: T, N, d, r0, x: F(), y: F(), z: F(), px: F(), py: F(), pz: F(), vx: F(), vy: F(), vz: F(), rad: F(), M, M0: M.slice(), pos: [0, 0, 0], pos0: [0, 0, 0], q: o.q.slice(), Q: new Float32Array(N * 4), ms: 0 }
  for (let i = 0; i < N; i++) { [S.x[i], S.y[i], S.z[i]] = P[i]; const k = i * 4, a = Math.random() * 6.28, b = Math.random() * 2 - 1, c = Math.sqrt(1 - b * b); S.Q[k] = c * Math.cos(a) * .7; S.Q[k + 1] = b * .7; S.Q[k + 2] = c * Math.sin(a) * .7; S.Q[k + 3] = .714; S.rad[i] = liquid ? r0 : r0 * (o.vary ? .72 + .5 * Math.random() ** 1.5 : 1) }
  S.h = liquid ? d * 1.95 : d * 1.24; const cap = N * (liquid ? 26 : 16); S.pi = new Uint16Array(cap); S.pj = new Uint16Array(cap); S.pw = new Float32Array(cap); S.nx = new Float32Array(cap); S.ny = new Float32Array(cap); S.nz = new Float32Array(cap); S.cap = cap
  S.lam = F(); S.rho = F(); S.ax = F(); S.ay = F(); S.az = F(); S.g2 = F(); S.nn = F(); S.cell = new Int32Array(N); S.next = new Int32Array(N)
  if (liquid) { const h = S.h; S.k1 = 315 / (64 * Math.PI * h ** 9); S.k2 = -45 / (Math.PI * h ** 6); let r = S.k1 * h ** 6, g = 0, n = Math.ceil(h / d); for (let a = -n; a <= n; a++) for (let b = -n; b <= n; b++) for (let c = -n; c <= n; c++) { const l = d * Math.hypot(a, b, c); if (l > 0 && l < h) { r += S.k1 * (h * h - l * l) ** 3; g += (S.k2 * (h - l) ** 2) ** 2 } } S.rho0 = r; S.G0 = g / r / r }
  postMessage({ ready: true, n: N, d, rad: S.rad.slice() })
}

/** 找出距離 h 以內的每一對 */
function pairs() {
  const { N, h, px, py, pz, cell, next, pos } = S, B = S.bound + h, n = Math.min(60, Math.ceil(2 * B / h)), n2 = n * n; let head = S.head; if (!head || head.length !== n2 * n) head = S.head = new Int32Array(n2 * n); head.fill(-1); const ih = 1 / h, ox = pos[0] - B, oy = pos[1] - B, oz = pos[2] - B, cl = v => v < 0 ? 0 : v >= n ? n - 1 : v | 0
  let c = 0; const { pi, pj, cap } = S, h2 = h * h
  for (let i = 0; i < N; i++) {
    const X = px[i], Y = py[i], Z = pz[i], a = cl((X - ox) * ih), b = cl((Y - oy) * ih), e = cl((Z - oz) * ih)      // 邊放邊找，每一對只會出現一次
    for (let u = a ? a - 1 : 0, U = a < n - 1 ? a + 1 : a; u <= U; u++) for (let v = b ? b - 1 : 0, V = b < n - 1 ? b + 1 : b; v <= V; v++) for (let w = e ? e - 1 : 0, W = e < n - 1 ? e + 1 : e; w <= W; w++) for (let j = head[u * n2 + v * n + w]; j >= 0; j = next[j]) { const x = X - px[j], y = Y - py[j], z = Z - pz[j]; if (x * x + y * y + z * z < h2 && c < cap) { pi[c] = i; pj[c++] = j } }
    const k = a * n2 + b * n + e; next[i] = head[k]; head[k] = i
  }
  S.np = c
}
/** 不讓粒子穿過容器；mu = 跟牆的摩擦 */
function walls(mu) {
  const { N, px, py, pz, x, y, z, rad, M, M0, pos, pos0, sdf } = S
  for (let i = 0; i < N; i++) {
    const X = px[i] - pos[0], Y = py[i] - pos[1], Z = pz[i] - pos[2]; let lx = M[0] * X + M[3] * Y + M[6] * Z, ly = M[1] * X + M[4] * Y + M[7] * Z, lz = M[2] * X + M[5] * Y + M[8] * Z; const r = Math.hypot(lx, lz), d = sd(sdf, ly, r), q = rad[i] - d; if (q <= 0) continue
    const k = r > 1e-6 ? (r + gr * q) / r : 1; lx *= k; lz *= k; ly += gu * q; const nx = r > 1e-6 ? gr * lx / (r * k || 1) : 0, nz = r > 1e-6 ? gr * lz / (r * k || 1) : 0
    let wx = M[0] * lx + M[1] * ly + M[2] * lz + pos[0], wy = M[3] * lx + M[4] * ly + M[5] * lz + pos[1], wz = M[6] * lx + M[7] * ly + M[8] * lz + pos[2]
    if (mu) {      // 相對牆面滑動的那一段，摩擦拉回來
      const ox = M0[0] * lx + M0[1] * ly + M0[2] * lz + pos0[0], oy = M0[3] * lx + M0[4] * ly + M0[5] * lz + pos0[1], oz = M0[6] * lx + M0[7] * ly + M0[8] * lz + pos0[2], Nx = M[0] * nx + M[1] * gu + M[2] * nz, Ny = M[3] * nx + M[4] * gu + M[5] * nz, Nz = M[6] * nx + M[7] * gu + M[8] * nz
      let dx = wx - x[i] - (wx - ox), dy = wy - y[i] - (wy - oy), dz = wz - z[i] - (wz - oz); const dn = dx * Nx + dy * Ny + dz * Nz; dx -= dn * Nx; dy -= dn * Ny; dz -= dn * Nz; const t = Math.hypot(dx, dy, dz), f = t > 1e-9 ? Math.min(1, mu * q / t) : 0; wx -= dx * f; wy -= dy * f; wz -= dz * f
    }
    px[i] = wx; py[i] = wy; pz[i] = wz
  }
}
function begin(dt, g) {
  const { N, x, y, z, px, py, pz, vx, vy, vz } = S, vm = S.d * .9 / dt; for (let i = 0; i < N; i++) { vx[i] += g[0] * dt; vy[i] += g[1] * dt; vz[i] += g[2] * dt; const v = Math.hypot(vx[i], vy[i], vz[i]); if (v > vm) { const k = vm / v; vx[i] *= k; vy[i] *= k; vz[i] *= k } px[i] = x[i] + vx[i] * dt; py[i] = y[i] + vy[i] * dt; pz[i] = z[i] + vz[i] * dt }
}
function finish(dt, keep, sleep) {
  const { N, x, y, z, px, py, pz, vx, vy, vz } = S, i1 = keep / dt; for (let i = 0; i < N; i++) { const a = px[i] - x[i], b = py[i] - y[i], c = pz[i] - z[i]; if (sleep && a * a + b * b + c * c < sleep) { vx[i] = vy[i] = vz[i] = 0; continue } vx[i] = a * i1; vy[i] = b * i1; vz[i] = c * i1; x[i] = px[i]; y[i] = py[i]; z[i] = pz[i] }
}
function liquid(dt, g) {
  begin(dt, g); walls(0); pairs(); const { N, np, pi, pj, pw, nx, ny, nz, px, py, pz, h, k1, k2, rho0, lam, rho, ax, ay, az, g2, vx, vy, vz, d } = S, h2 = h * h, w0 = k1 * h2 ** 3, ir = 1 / rho0, eps = S.G0 * .12
  for (let it = 0; it < 4; it++) {
    rho.fill(w0); ax.fill(0); ay.fill(0); az.fill(0); g2.fill(0)
    for (let c = 0; c < np; c++) {
      const i = pi[c], j = pj[c]; let x = px[i] - px[j], y = py[i] - py[j], z = pz[i] - pz[j]; const r2 = x * x + y * y + z * z; if (r2 >= h2) { pw[c] = 0; continue } let r = Math.sqrt(r2); if (r < 1e-6) { x = 1e-6; r = 1e-6 }
      const q = h2 - r2, w = k1 * q * q * q, e = h - r, s = k2 * e * e * ir, m = s / r; rho[i] += w; rho[j] += w; pw[c] = s; x *= m; y *= m; z *= m; nx[c] = x; ny[c] = y; nz[c] = z; ax[i] += x; ay[i] += y; az[i] += z; ax[j] -= x; ay[j] -= y; az[j] -= z; const t = s * s; g2[i] += t; g2[j] += t
    }
    for (let i = 0; i < N; i++) { const C = rho[i] * ir - 1; lam[i] = C > 0 ? -C / (g2[i] + ax[i] * ax[i] + ay[i] * ay[i] + az[i] * az[i] + eps) : 0 } ax.fill(0); ay.fill(0); az.fill(0)
    for (let c = 0; c < np; c++) { if (!pw[c]) continue; const i = pi[c], j = pj[c], l = lam[i] + lam[j]; if (!l) continue; const x = nx[c] * l, y = ny[c] * l, z = nz[c] * l; ax[i] += x; ay[i] += y; az[i] += z; ax[j] -= x; ay[j] -= y; az[j] -= z }
    for (let i = 0; i < N; i++) { px[i] += ax[i]; py[i] += ay[i]; pz[i] += az[i] } walls(it === 3 ? S.stick ?? .02 : 0)
  }
  finish(dt, 1, 0)      // 黏度與表面張力：鄰居速度互相拉近、距離遠一點的互相吸住
  const vis = S.visc, ten = S.tension * dt / d; ax.fill(0); ay.fill(0); az.fill(0); g2.fill(0)
  for (let c = 0; c < np; c++) { const i = pi[c], j = pj[c], x = px[j] - px[i], y = py[j] - py[i], z = pz[j] - pz[i], r = Math.sqrt(x * x + y * y + z * z) + 1e-9; if (r >= h) continue; const q = 1 - r / h, w = vis * q, t = r > d ? ten * q * (r / d - 1) * 4 / r : 0, X = (vx[j] - vx[i]) * w + x * t, Y = (vy[j] - vy[i]) * w + y * t, Z = (vz[j] - vz[i]) * w + z * t; ax[i] += X; ay[i] += Y; az[i] += Z; ax[j] -= X; ay[j] -= Y; az[j] -= Z; g2[i]++; g2[j]++ }
  for (let i = 0; i < N; i++) { vx[i] += ax[i]; vy[i] += ay[i]; vz[i] += az[i]; S.nn[i] = g2[i]; const v = Math.hypot(vx[i], vy[i], vz[i]); if (v < .4) { const k = .8 + .5 * v; vx[i] *= k; vy[i] *= k; vz[i] *= k } }
}
function grains(dt, g) {
  begin(dt, g); let vm = 0; for (let i = 0; i < S.N; i++) { const v = S.vx[i] ** 2 + S.vy[i] ** 2 + S.vz[i] ** 2; if (v > vm) vm = v } S.run = (S.run ?? 9) + Math.sqrt(vm) * dt; if (S.run > S.d * .1) { pairs(); S.run = Math.sqrt(vm) * dt }
  const { np, pi, pj, px, py, pz, x, y, z, rad } = S, ms = .75, mk = .55
  for (let it = 0; it < 4; it++) {
    for (let c = 0; c < np; c++) {
      const i = pi[c], j = pj[c], s = rad[i] + rad[j]; let a = px[i] - px[j], b = py[i] - py[j], e = pz[i] - pz[j]; const r2 = a * a + b * b + e * e; if (r2 >= s * s) continue; const r = Math.sqrt(r2) || 1e-6, q = s - r; a /= r; b /= r; e /= r; const k = q * .5
      px[i] += a * k; py[i] += b * k; pz[i] += e * k; px[j] -= a * k; py[j] -= b * k; pz[j] -= e * k
      let u = px[i] - x[i] - px[j] + x[j], v = py[i] - y[i] - py[j] + y[j], w = pz[i] - z[i] - pz[j] + z[j]; const n = u * a + v * b + w * e; u -= n * a; v -= n * b; w -= n * e; const t = Math.sqrt(u * u + v * v + w * w); if (t < 1e-9) continue; const f = (t < ms * q ? 1 : Math.min(1, mk * q / t)) * .5; px[i] -= u * f; py[i] -= v * f; pz[i] -= w * f; px[j] += u * f; py[j] += v * f; pz[j] += w * f
    }
    walls(.55)
  }
  finish(dt, .9985, (S.d * .0012) ** 2)
}
function frame(m) {
  const t0 = performance.now(), sub = S.kind === 'liquid' ? 1 : 3, dt = Math.min(1 / 45, m.dt) / sub, q0 = S.q, p0 = S.pos.slice(), dot = q0[0] * m.q[0] + q0[1] * m.q[1] + q0[2] * m.q[2] + q0[3] * m.q[3], sg = dot < 0 ? -1 : 1, q = [0, 0, 0, 0]
  const X0 = S.kind === 'grain' ? [S.x.slice(), S.y.slice(), S.z.slice()] : null
  for (let s = 1; s <= sub; s++) { const k = s / sub; for (let i = 0; i < 4; i++) q[i] = q0[i] * (1 - k) + m.q[i] * sg * k; const l = Math.hypot(...q); for (let i = 0; i < 4; i++) q[i] /= l; S.M0.set(S.M); mat(q, S.M); S.pos0 = S.pos.slice(); for (let i = 0; i < 3; i++) S.pos[i] = p0[i] + (m.pos[i] - p0[i]) * k; S.kind === 'liquid' ? liquid(dt, m.g) : grains(dt, m.g) }
  S.q = q.slice(); const N = S.N; let out = m.buf ? new Float32Array(m.buf) : null
  if (S.kind === 'liquid') { if (!out || out.length !== N * 4) out = new Float32Array(N * 4); for (let i = 0, k = 0; i < N; i++) { out[k++] = S.x[i]; out[k++] = S.y[i]; out[k++] = S.z[i]; out[k++] = Math.min(1, Math.hypot(S.vx[i], S.vy[i], S.vz[i]) * .16 * (S.nn[i] < 18 ? 1.6 : .7)) } }
  else {
    if (!out || out.length !== N * 16) out = new Float32Array(N * 16); const Q = S.Q
    for (let i = 0; i < N; i++) {      // 顆粒順著移動方向滾
      const a = S.x[i] - X0[0][i], b = S.y[i] - X0[1][i], c = S.z[i] - X0[2][i], k = i * 4, r = S.rad[i]; if (a * a + b * b + c * c > 1e-8) { const s = .4 / r, wx = c * s, wy = (a - c) * s * .4, wz = -a * s + b * s * .3, X = Q[k], Y = Q[k + 1], Z = Q[k + 2], W = Q[k + 3]; let nx = X + (wx * W + wy * Z - wz * Y) * .5, ny = Y + (wy * W + wz * X - wx * Z) * .5, nz = Z + (wz * W + wx * Y - wy * X) * .5, nw = W - (wx * X + wy * Y + wz * Z) * .5; const l = 1 / Math.sqrt(nx * nx + ny * ny + nz * nz + nw * nw); Q[k] = nx * l; Q[k + 1] = ny * l; Q[k + 2] = nz * l; Q[k + 3] = nw * l }
      const x = Q[k], y = Q[k + 1], z = Q[k + 2], w = Q[k + 3], o = i * 16, e = r * 2; out[o] = (1 - 2 * (y * y + z * z)) * e; out[o + 1] = 2 * (x * y + w * z) * e; out[o + 2] = 2 * (x * z - w * y) * e; out[o + 3] = 0; out[o + 4] = 2 * (x * y - w * z) * e; out[o + 5] = (1 - 2 * (x * x + z * z)) * e; out[o + 6] = 2 * (y * z + w * x) * e; out[o + 7] = 0; out[o + 8] = 2 * (x * z + w * y) * e; out[o + 9] = 2 * (y * z - w * x) * e; out[o + 10] = (1 - 2 * (x * x + y * y)) * e; out[o + 11] = 0; out[o + 12] = S.x[i]; out[o + 13] = S.y[i]; out[o + 14] = S.z[i]; out[o + 15] = 1
    }
  }
  S.ms = S.ms * .9 + (performance.now() - t0) * .1; postMessage({ buf: out.buffer, q: S.q, pos: S.pos.slice(), ms: S.ms, id: m.id }, [out.buffer])
}
