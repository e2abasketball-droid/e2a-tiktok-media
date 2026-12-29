// node src/E2A_SPORTS_ENGINE/tests/run.mjs [name]      (from template/): bundles each *.test.ts with esbuild and runs it in node
import {build} from 'esbuild';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
const dir = path.dirname(new URL(import.meta.url).pathname), want = process.argv[2]; let bad = 0;
for (const f of fs.readdirSync(dir).filter((x) => x.endsWith('.test.ts') && (!want || x.startsWith(want)))) {
  const out = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'e2ase-')), 'test.mjs');
  await build({entryPoints: [path.join(dir, f)], bundle: true, format: 'esm', platform: 'node', outfile: out, logLevel: 'error'});
  console.log(`\n== ${f}`);
  if (spawnSync(process.execPath, [out], {stdio: 'inherit'}).status) bad++;
}
process.exit(bad ? 1 : 0);
