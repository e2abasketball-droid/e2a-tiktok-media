// E2A Padel Studio: small bundle (athletes, play, brand, fonts). node scripts/padel-bundle.mjs [out dir] [--v2]      (run from template/)
import {bundle} from '@remotion/bundler';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
const arg = process.argv.slice(2), v2 = arg.includes('--v2'), dir = arg.find((a) => !a.startsWith('--')) ?? (v2 ? '/tmp/padel/bundle2' : '/tmp/padel/bundle');
const out = path.resolve(dir), pub = fs.mkdtempSync(path.join(os.tmpdir(), 'padel-pub-')), t0 = Date.now();
for (const [a, b] of [['padel', 'padel'], ['gev2/athletes', 'gev2/athletes'], ['inter.woff2', 'inter.woff2']]) { fs.mkdirSync(path.dirname(path.join(pub, b)), {recursive: true}); fs.cpSync(path.join('public', a), path.join(pub, b), {recursive: true}); }
fs.rmSync(out, {recursive: true, force: true});
fs.mkdirSync(path.dirname(out), {recursive: true});
await bundle({entryPoint: path.resolve(v2 ? 'src/padel/v2/entry.tsx' : 'src/padel/entry.tsx'), outDir: out, publicDir: pub, onProgress: () => {}});
fs.rmSync(pub, {recursive: true, force: true});
console.log('bundle', out, ((Date.now() - t0) / 1000).toFixed(1) + 's');
