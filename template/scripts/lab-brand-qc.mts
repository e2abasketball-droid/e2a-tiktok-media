// E2A Lab P10 Brand Engine v2 QC: contrast + font + distinctness checks for brand JSONs. Exit 1 on any failure.
//   node --experimental-strip-types scripts/lab-brand-qc.mts src/lab/brands/A.json [B.json ...] [--out qc.json]
import fs from 'node:fs';
import path from 'node:path';
import {contrast} from '../src/lab/brandkit.ts';
import type {BrandConfig} from '../src/lab/brandkit.ts';
import {deriveBrand3D, identityColour} from '../src/lab/brandDerive.ts';

const FONT_FILES: Record<string, string> = {Anton: 'anton.woff2', Inter: 'inter.woff2', 'Barlow Condensed': 'fonts/e2a/BarlowCondensed-800.woff2',
  'Barlow Semi Condensed': 'fonts/e2a/BarlowSemiCondensed-600.woff2', Archivo: 'fonts/e2a/Archivo-var.woff2', 'Archivo Black': 'fonts/e2a/ArchivoBlack-400.woff2',
  'Inter Tight': 'fonts/e2a/InterTight-var.woff2'};
const args = process.argv.slice(2);
const outI = args.indexOf('--out'); const out = outI >= 0 ? args[outI + 1] : null;
const files = args.filter((a, i) => a.endsWith('.json') && i !== outI + 1 || (outI < 0 && a.endsWith('.json')));
const r2 = (v: number) => Math.round(v * 100) / 100;
const report: Record<string, unknown>[] = [];
let fail = 0;
const ids: {id: string; identity: string; supersedes?: string}[] = [];
for (const f of files) {
  const b = JSON.parse(fs.readFileSync(f, 'utf8')) as BrandConfig;
  const d = deriveBrand3D(b, 'x.png');
  const checks = d.qc.map((q) => ({...q}));
  const idc = identityColour(b);
  const onId = contrast('#FFFFFF', idc) >= contrast('#15171A', idc) ? '#FFFFFF' : '#15171A';
  checks.push({check: 'text_on_identity_tile', value: r2(contrast(onId, idc)), min: 3, pass: contrast(onId, idc) >= 3});
  checks.push({check: 'accent_text_on_primary (large)', value: r2(contrast(b.secondary, b.primary)), min: 3, pass: contrast(b.secondary, b.primary) >= 3});
  for (const k of ['display_font', 'body_font'] as const) {
    const fam = b.v2?.[k];
    if (!fam) continue;
    const ok = !!FONT_FILES[fam] && fs.existsSync(path.join('public', FONT_FILES[fam]));
    checks.push({check: `${k}_bundled (${fam})`, value: ok ? 1 : 0, min: 1, pass: ok});
  }
  const bad = checks.filter((c) => !c.pass);
  fail += bad.length;
  ids.push({id: b.client_id, identity: idc, supersedes: b.supersedes});
  report.push({client_id: b.client_id, name: b.name, is_demo: b.is_demo, identity: idc, checks});
  console.log(`${bad.length ? 'FAIL' : 'PASS'} ${b.client_id} (${b.name})`);
  for (const c of checks) console.log(`   ${c.pass ? 'ok ' : 'BAD'} ${c.check.padEnd(34)} ${String(c.value).padStart(6)} (min ${c.min})`);
}
// distinctness: identity colours of different brands must not be confusable (contrast >= 1.3 or a clear hue gap)
const hue = (h: string) => { const [r, g, b] = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255); const mx = Math.max(r, g, b), mn = Math.min(r, g, b);
  if (mx === mn) return -1; const dd = mx - mn; let x = mx === r ? ((g - b) / dd) % 6 : mx === g ? (b - r) / dd + 2 : (r - g) / dd + 4; return (x * 60 + 360) % 360; };
for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) {
  const c = contrast(ids[i].identity, ids[j].identity); const h1 = hue(ids[i].identity), h2 = hue(ids[j].identity);
  const dh = h1 < 0 || h2 < 0 ? 180 : Math.min(Math.abs(h1 - h2), 360 - Math.abs(h1 - h2));
  // a fixed variant (v.supersedes = the old id) is MEANT to look like the demo it replaces: pair reported, not counted
  const sup = ids[i].supersedes === ids[j].id || ids[j].supersedes === ids[i].id;
  if (sup) { console.log(`skip distinct ${ids[i].id} vs ${ids[j].id}: fixed variant (supersedes), contrast ${r2(c)}, hue gap ${Math.round(dh)} deg`); continue; }
  const ok = c >= 1.3 || dh >= 40;
  if (!ok) fail++;
  console.log(`${ok ? 'ok ' : 'BAD'} distinct ${ids[i].id} vs ${ids[j].id}: contrast ${r2(c)}, hue gap ${Math.round(dh)} deg`);
}
if (out) fs.writeFileSync(out, JSON.stringify({report, failures: fail}, null, 1));
console.log(fail ? `QC FAIL (${fail})` : 'QC PASS');
process.exit(fail ? 1 : 0);
