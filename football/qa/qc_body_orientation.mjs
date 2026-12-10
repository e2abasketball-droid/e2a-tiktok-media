// Runner: bundles qc_body_orientation.ts with the football esbuild and executes it.
//   node football/qa/qc_body_orientation.mjs [out.json]
import {build} from '../remotion/node_modules/esbuild/lib/main.js';
import fs from 'node:fs';
import path from 'node:path';
import url from 'node:url';

const here = path.dirname(url.fileURLToPath(import.meta.url));
const tmp = path.join(here, `.qc_bo_${process.pid}.mjs`);
await build({entryPoints: [path.join(here, 'qc_body_orientation.ts')], bundle: true, format: 'esm', platform: 'node', outfile: tmp, logLevel: 'error'});
if (process.argv[2]) process.env.QC_JSON = path.resolve(process.argv[2]);
try {
  await import(url.pathToFileURL(tmp).href);
} finally {
  fs.unlinkSync(tmp);
}
