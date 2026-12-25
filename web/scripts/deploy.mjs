// 把 web/dist 發布到 gh-pages 分支（GitHub Pages）。 npm run deploy
import { execFileSync } from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { fileURLToPath } from 'node:url'
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), dist = path.join(root, 'web/dist'), index = path.join(os.tmpdir(), `pages-index-${process.pid}`)
const git = (...a) => execFileSync('git', ['-c', 'core.autocrlf=false', ...a], { cwd: dist, encoding: 'utf8', maxBuffer: 1 << 26, env: { ...process.env, GIT_DIR: path.join(root, '.git'), GIT_WORK_TREE: dist, GIT_INDEX_FILE: index } }).trim()
fs.writeFileSync(path.join(dist, '.nojekyll'), '')
try {
  git('add', '-A', '-f', '.'); const tree = git('write-tree')
  const commit = git('commit-tree', tree, '-m', `線上網站 ${git('rev-parse', '--short', 'HEAD')}`)      // 每次都是單一提交，不累積舊檔
  git('push', '--force', 'origin', `${commit}:refs/heads/gh-pages`); console.log('已發布', commit.slice(0, 7))
} finally { fs.rmSync(index, { force: true }) }
