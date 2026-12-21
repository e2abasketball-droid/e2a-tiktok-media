// Render SVG files to PNG (and optionally PDF) with Playwright Chromium (offline). Used for QC contact sheets and the
// DEMO certificate PNG/PDF.   NODE_PATH=$(npm root -g) node tools/learn_assess/svg_render.js in.svg out.png [out.pdf] [scale]
const {chromium} = require('playwright');
const fs = require('fs');
(async () => {
  const [inp, png, pdf, scaleArg] = process.argv.slice(2);
  const svg = fs.readFileSync(inp, 'utf8');
  const m = svg.match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/);
  const w = Math.ceil(+m[1]), h = Math.ceil(+m[2]);
  const scale = +(scaleArg || 1);
  const browser = await chromium.launch();
  const page = await browser.newPage({viewport: {width: w, height: h}, deviceScaleFactor: scale});
  await page.setContent(`<!doctype html><html><head><style>html,body{margin:0;padding:0;background:#0B1C3D}svg{display:block;width:${w}px;height:${h}px}</style></head><body>${svg}</body></html>`);
  await page.waitForTimeout(150);
  if (png) await page.screenshot({path: png, clip: {x: 0, y: 0, width: w, height: h}});
  if (pdf && pdf !== '-') await page.pdf({path: pdf, width: w + 'px', height: h + 'px', printBackground: true, pageRanges: '1'});
  await browser.close();
  console.log('rendered', png || '', pdf || '');
})().catch((e) => { console.error(e); process.exit(1); });
