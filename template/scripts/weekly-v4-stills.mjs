// E2A Weekly V3 test stills: one browser, many frames. Run from template/: node scripts/weekly-v3-stills.mjs <props.json> <outdir> <scale> <frame...>
// Needs a bundle at /tmp/w/bundle4c (npx remotion bundle src/index.ts --out-dir /tmp/w/bundle3).
// usage: node stills.mjs props.json outdir scale frame1 frame2 ...
import {openBrowser, selectComposition, renderStill} from '@remotion/renderer';
import fs from 'fs';
const [,, propsPath, outDir, scale, ...frames] = process.argv;
const inputProps = JSON.parse(fs.readFileSync(propsPath, 'utf8'));
const browser = await openBrowser('chrome', {browserExecutable: '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell', chromiumOptions: {gl: 'swangle'}});
const serveUrl = '/tmp/w/bundle4c';
const comp = await selectComposition({serveUrl, id: 'E2AWeeklyV4', inputProps, puppeteerInstance: browser});
fs.mkdirSync(outDir, {recursive: true});
for (const f of frames) {
  await renderStill({composition: comp, serveUrl, frame: Number(f), output: `${outDir}/f${String(f).padStart(5,'0')}.jpg`, inputProps,
    imageFormat: 'jpeg', jpegQuality: 85, scale: Number(scale), puppeteerInstance: browser, timeoutInMilliseconds: 120000});
}
await browser.close({silent: true});
console.log('done', frames.length);
