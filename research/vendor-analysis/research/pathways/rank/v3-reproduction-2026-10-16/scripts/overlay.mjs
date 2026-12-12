// Overlay the verified pre-re-pass backup onto the sandbox copy. Reads the backup only.
// usage: node overlay.mjs <backupDir> <sandboxRoot> <logFile> [--dry]
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
const [backupDir, root, logFile, dry] = process.argv.slice(2);
const KEEP = new Set(['akathisia-rank.html', 'akathisia-rank-data.js']);
const KEEP_PREFIX = 'pathways/rank/repass-v3-20261015/';
const sha = b => createHash('sha256').update(b).digest('hex');
const sums = fs.readFileSync(path.join(backupDir, 'SHA256SUMS'), 'utf8').replace(/^﻿/u, '').trim().split(/\r?\n/).map(l => {
  const m = l.match(/^([a-f0-9]{64}) \*(.+)$/); if (!m) throw new Error('bad line ' + l); return {sha256: m[1], path: m[2]};
});
const manifest = JSON.parse(fs.readFileSync(path.join(backupDir, 'BACKUP-MANIFEST.json'), 'utf8').replace(/^﻿/u, ''));
const manMap = new Map(manifest.sources.map(s => [s.path.replaceAll('\\', '/'), s.sha256]));
const log = {sums: sums.length, manifestSources: manifest.sources.length, sumsVsManifestMismatch: [], backupHashMismatch: [],
  kept: [], alreadyIdentical: [], restoredChanged: [], restoredMissing: [], postVerifyFail: []};
for (const e of sums) {
  if (manMap.get(e.path) !== e.sha256) log.sumsVsManifestMismatch.push(e.path);
  const src = path.join(backupDir, e.path), dst = path.join(root, e.path);
  const srcBytes = fs.readFileSync(src);
  if (sha(srcBytes) !== e.sha256) { log.backupHashMismatch.push(e.path); continue; }
  if (KEEP.has(e.path) || e.path.startsWith(KEEP_PREFIX)) {
    log.kept.push({path: e.path, backup: e.sha256, sandbox: fs.existsSync(dst) ? sha(fs.readFileSync(dst)) : null}); continue;
  }
  const exists = fs.existsSync(dst);
  const before = exists ? sha(fs.readFileSync(dst)) : null;
  if (before === e.sha256) { log.alreadyIdentical.push(e.path); continue; }
  (exists ? log.restoredChanged : log.restoredMissing).push({path: e.path, before, after: e.sha256});
  if (dry) continue;
  fs.mkdirSync(path.dirname(dst), {recursive: true});
  fs.copyFileSync(src, dst);
  const t = fs.statSync(src); fs.utimesSync(dst, t.atime, t.mtime);
  if (sha(fs.readFileSync(dst)) !== e.sha256) log.postVerifyFail.push(e.path);
}
fs.writeFileSync(logFile, JSON.stringify(log, null, 2) + '\n');
console.log(JSON.stringify({dry: !!dry, sums: log.sums, manifestSources: log.manifestSources, sumsVsManifestMismatch: log.sumsVsManifestMismatch.length,
  backupHashMismatch: log.backupHashMismatch.length, kept: log.kept.length, alreadyIdentical: log.alreadyIdentical.length,
  restoredChanged: log.restoredChanged.map(x => x.path), restoredMissing: log.restoredMissing.map(x => x.path), postVerifyFail: log.postVerifyFail}, null, 2));
