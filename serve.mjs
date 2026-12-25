// 本機開啟長渡號網站：node serve.mjs  (或雙擊「開啟長渡號.bat」)
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { exec } from 'node:child_process'
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), 'web', 'dist'), port = 5191
const T = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.jpg': 'image/jpeg', '.glb': 'model/gltf-binary', '.bin': 'application/octet-stream' }
const url = `http://localhost:${port}/`, open = () => process.argv.includes('--no-open') || exec(`start "" "${url}"`)
http.createServer((q, r) => {
  const p = path.normalize(path.join(root, decodeURIComponent(new URL(q.url, url).pathname))); const f = p.endsWith(path.sep) ? path.join(p, 'index.html') : p
  if (!f.startsWith(root) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { r.writeHead(404); return r.end('not found') }
  r.writeHead(200, { 'content-type': T[path.extname(f)] ?? 'application/octet-stream', 'content-length': fs.statSync(f).size, 'cache-control': 'no-cache' }); fs.createReadStream(f).pipe(r)
}).on('error', e => { if (e.code === 'EADDRINUSE') { console.log('網站已經開著，直接打開瀏覽器'); open() } else throw e }).listen(port, '127.0.0.1', () => { console.log(`長渡號已啟動：${url}\n關閉這個視窗就會停止。`); open() })
