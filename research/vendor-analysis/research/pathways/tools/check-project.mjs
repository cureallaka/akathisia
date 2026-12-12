// Current offline checks only. No rebuilds, model calls, or --bank writes.
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const flags = process.argv.slice(2);
if (flags.some(flag => flag !== '--browser')) throw new Error('Usage: node pathways/tools/check-project.mjs [--browser]');
async function run(args) {
  console.log(`\nChecking ${args.join(' ')}\n`);
  await new Promise((resolve, reject) => {
    const child = spawn(process.execPath, args, { cwd: ROOT, stdio: 'inherit', windowsHide: true });
    child.once('error', reject);
    child.once('exit', (code, signal) => code === 0 ? resolve() : reject(new Error(`${args[0]} failed (${signal || code})`)));
  });
}

await run(['--test', 'pathways/tools/test-catalog-integrity.mjs',
  'pathways/tools/test-legacy-rank-write-guard.mjs', 'pathways/tools/test-rank-v3-evidence.mjs',
  'pathways/rank/mpr/tools/test-mpr-coverage.mjs', 'pathways/tools/test-claim-support.mjs',
  'pathways/tools/test-page-nav.mjs', 'pathways/tools/test-page-theme.mjs']);

if (flags.includes('--browser')) {
  const mime = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
    '.json': 'application/json; charset=utf-8', '.md': 'text/plain; charset=utf-8', '.png': 'image/png' };
  const server = http.createServer((req, res) => {
    try {
      const pathname = decodeURIComponent(new URL(req.url, 'http://127.0.0.1').pathname);
      const file = path.resolve(ROOT, '.' + pathname);
      const relative = path.relative(ROOT, file);
      if (relative.startsWith('..') || path.isAbsolute(relative)) { res.writeHead(403).end(); return; }
      if (!fs.existsSync(file) || !fs.statSync(file).isFile()) { res.writeHead(404).end(); return; }
      res.writeHead(200, { 'content-type': mime[path.extname(file)] || 'application/octet-stream' });
      if (req.method === 'HEAD') { res.end(); return; }
      fs.createReadStream(file).pipe(res);
    } catch { res.writeHead(400).end(); }
  });
  await new Promise((resolve, reject) => { server.once('error', reject); server.listen(0, '127.0.0.1', resolve); });
  try {
    for (const name of ['akathisia-v2', 'dashboard', 'export']) await run([`pathways/tools/test-${name}-browser.mjs`]);
    await run(['pathways/tools/test-rank-v3-browser.mjs', `http://127.0.0.1:${server.address().port}/akathisia-rank.html`]);
  } finally { await new Promise(resolve => server.close(resolve)); }
}

console.log('\nCURRENT PROJECT CHECKS PASSED');
console.log('Scope: current viewer/data integrity; the 241-record corpus has not been re-ranked.');
console.log('Historical v2 suites and sealed 119-input rebuild/preservation checks are separate; they are not passing live-corpus checks.');
