// Playwright smoke test of the offline QA dashboard (desktop + mobile, 0 console errors, filters, empty states).
//   NODE_PATH=$(npm root -g) node interactive/learn-qa-dashboard/smoke_test.js [html] [screenshot_dir]
const path = require('path');
const fs = require('fs');
const {chromium} = require('playwright');

const html = path.resolve(process.argv[2] || path.join(__dirname, 'dist', 'e2a-learn-qa-dashboard.html'));
const shots = process.argv[3] || '';
const fail = (m) => { console.error('FAIL', m); process.exitCode = 1; };

(async () => {
  const browser = await chromium.launch();
  for (const [name, vp] of [['desktop', {width: 1440, height: 900}], ['mobile', {width: 390, height: 844}]]) {
    const ctx = await browser.newContext({viewport: vp, deviceScaleFactor: name === 'mobile' ? 2 : 1});
    const page = await ctx.newPage();
    const errors = [];
    page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
    page.on('pageerror', (e) => errors.push(String(e)));
    await page.goto('file://' + html);
    const total = await page.$$eval('#rows tbody tr', (r) => r.length);
    if (total < 1) fail(name + ': no rows rendered');
    const vrows = await page.$$eval('.vrow', (r) => r.length);
    if (vrows !== 60) fail(name + ': expected 60 video rows, got ' + vrows);
    if (!(await page.textContent('#tl')).includes('Select a video')) fail(name + ': timeline empty state missing');
    if (shots) await page.screenshot({path: path.join(shots, `qa-dashboard-${name}-overview.png`), fullPage: name === 'desktop'});
    // class filter via KPI tile
    await page.click('.kpi[data-c="critical error"]');
    const pills = await page.$$eval('#rows .pill', (p) => [...new Set(p.map((x) => x.textContent))]);
    if (pills.length !== 1 || pills[0] !== 'critical error') fail(name + ': class filter shows ' + pills.join(','));
    // per-video timeline
    await page.selectOption('#f-video', 'E2AL-004');
    const marks = await page.$$eval('#tl rect.f', (r) => r.length);
    if (marks < 1) fail(name + ': no timeline marks for E2AL-004');
    if (shots) await page.screenshot({path: path.join(shots, `qa-dashboard-${name}-E2AL-004-critical.png`), fullPage: name === 'desktop'});
    // empty state: a detector that does not exist in this video
    await page.click('#reset');
    await page.selectOption('#f-video', 'E2AL-001');
    await page.selectOption('#f-class', 'critical error');
    const empty = await page.textContent('#rows');
    if (!/No findings match/.test(empty)) fail(name + ': empty state missing for E2AL-001 critical');
    if (!/No findings in E2AL-001/.test(await page.textContent('#tl'))) fail(name + ': timeline empty state missing');
    // search
    await page.click('#reset');
    await page.fill('#f-q', 'B-DOUBLE-DRIBBLE');
    const dd = await page.$$eval('#rows tbody tr', (r) => r.length);
    if (dd < 1) fail(name + ': search found nothing');
    if (errors.length) fail(name + ': console errors ' + errors.join(' | '));
    console.log(`${name}: rows=${total} videos=${vrows} E2AL-004 marks=${marks} search=${dd} console_errors=${errors.length}`);
    await ctx.close();
  }
  await browser.close();
  if (!process.exitCode) console.log('SMOKE OK');
})();
