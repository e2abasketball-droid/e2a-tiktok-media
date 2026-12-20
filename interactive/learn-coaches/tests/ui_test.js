// UI test for the coaches prototype: NODE_PATH=$(npm root -g) node interactive/learn-coaches/tests/ui_test.js [screenshot_dir]
// Checks desktop / tablet / mobile, 0 console errors, theme switch (white-label), assignment, assessment builder,
// recommendations, session export (.html + .md downloads), season plan, no horizontal overflow.
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const FILE = 'file://' + path.resolve(__dirname, '..', 'dist', 'e2a-learn-coaches.html');
const SHOTS = process.argv[2] || null;
let pass = 0, fail = 0;
const ok = (cond, msg) => { if (cond) { pass++; console.log('  ok  ' + msg); } else { fail++; console.log('  FAIL ' + msg); } };

(async () => {
  const browser = await chromium.launch();
  const views = [['desktop', 1366, 900], ['tablet', 820, 1180], ['mobile', 390, 844]];
  for (const [name, w, h] of views) {
    console.log(`# ${name} ${w}x${h}`);
    const ctx = await browser.newContext({ viewport: { width: w, height: h }, acceptDownloads: true });
    const page = await ctx.newPage();
    const errors = [];
    page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
    page.on('pageerror', (e) => errors.push(String(e)));
    await page.goto(FILE);
    const overflow = async () => page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    const shot = async (n) => { if (SHOTS) await page.screenshot({ path: path.join(SHOTS, `coaches_${name}_${n}.png`), fullPage: n !== 'dashboard_top' }); };

    // dashboard
    ok(await page.locator('.demo-banner').innerText().then((t) => t.includes('DEMO DATA')), 'global DEMO DATA banner');
    ok(await page.locator('h1 .demo-tag').count() === 1, 'dashboard heading carries DEMO DATA tag');
    const nPlayers = +(await page.locator('[data-k=players]').innerText());
    ok(nPlayers >= 9, `dashboard players KPI = ${nPlayers}`);
    ok(await page.locator('svg.chart[role=img]').count() >= 2, 'accessible SVG charts (role=img) present');
    ok(await page.locator('svg.chart title').count() >= 1, 'chart has <title>');
    ok(await page.locator('table.hm tbody tr').count() === nPlayers, 'heatmap has one row per player');
    ok(!(await overflow()), 'no horizontal overflow on dashboard');
    if (SHOTS) await page.screenshot({ path: path.join(SHOTS, `coaches_${name}_dashboard.png`), fullPage: false });

    // theme switch: every club re-skins the app
    const ids = await page.locator('#club option').evaluateAll((o) => o.map((x) => x.value));
    ok(ids.length === 4, `4 themes (E2A + 3 demo clubs): ${ids.join(', ')}`);
    const bgs = new Set(), names = new Set();
    for (const id of ids) {
      await page.selectOption('#club', id);
      bgs.add(await page.evaluate(() => getComputedStyle(document.body).backgroundColor));
      names.add(await page.locator('#brand .nm').innerText());
      ok(await page.evaluate((i) => document.documentElement.dataset.club === i, id), `theme ${id} applied`);
      if (id !== 'E2A') ok(await page.locator('#brand svg[aria-label*="fictional"]').count() === 1, `${id} shows its original crest`);
      if (name === 'desktop' && SHOTS) await page.screenshot({ path: path.join(SHOTS, `coaches_theme_${id}.png`) });
    }
    ok(bgs.size === 4 && names.size === 4, `4 distinct backgrounds and app names after switching (${bgs.size}/${names.size})`);
    await page.selectOption('#club', 'DEMO_CLUB_QK');
    await page.reload();
    ok(await page.evaluate(() => document.documentElement.dataset.club) === 'DEMO_CLUB_QK', 'theme persists after reload');

    // club page
    await page.goto(FILE + '#/club');
    ok(await page.locator('.clubcard').count() === 4, 'club page lists 4 themes');
    await page.click('.clubcard[data-club=DEMO_ACADEMY_SH]');
    ok(await page.evaluate(() => document.documentElement.style.colorScheme) === 'light', 'light theme (Saltmere) applied from club page');
    ok(await page.locator('.kitrow svg').count() === 2, 'home + away kit previews');
    ok(await page.locator('td.st-d').count() === 0, 'all contrast checks pass for the selected club');
    await shot('club');

    // players
    await page.goto(FILE + '#/players');
    ok(await page.locator('tbody tr').first().isVisible(), 'roster visible');
    await page.locator('tbody tr th a').first().click();
    ok((await page.locator('h1').innerText()).includes('DEMO DATA'), 'player detail labelled DEMO DATA');

    // assign
    await page.goto(FILE + '#/assign');
    const before = await page.locator('tbody tr').count();
    await page.selectOption('#a-ref', 'E2AL-034');
    await page.click('#af button[type=submit]');
    ok(await page.locator('tbody tr').count() === before + 1, 'assigning a lesson adds a row');
    ok(await page.locator('text=added by you').count() >= 1, 'user assignment marked');
    await page.locator('tbody tr:has-text("added by you") [data-del]').first().click();
    ok(await page.locator('tbody tr').count() === before, 'remove assignment');
    if (name === 'desktop') await shot('assign');

    // assessment builder -> simulated results
    await page.goto(FILE + '#/assess');
    ok(await page.locator('#c-save').isDisabled(), 'save disabled with < 3 items');
    const boxes = page.locator('#c-items input[type=checkbox]');
    for (let i = 0; i < 4; i++) await boxes.nth(i).check();
    ok((await page.locator('#c-n').innerText()).startsWith('4'), 'item counter = 4');
    await page.fill('#c-title', 'UI test assessment');
    await page.click('#c-save');
    await page.waitForSelector('h1:has-text("UI test assessment")');
    ok((await page.locator('main').innerText()).includes('SIMULATED'), 'results labelled SIMULATED');
    ok(await page.locator('main table').nth(0).locator('tbody tr').count() === 4, 'result review: 4 questions');
    await shot('assessment_result');

    // recommendations
    await page.goto(FILE + '#/recommend');
    const recs = await page.locator('article.rec').count();
    ok(recs >= 1, `recommendations rendered: ${recs}`);
    ok(await page.locator('article.rec .why').count() >= recs, 'every recommendation explains its rule');
    await page.locator('[data-add]').first().click();
    await shot('recommendations');

    // session planner + export
    await page.goto(FILE + '#/session');
    ok(await page.locator('.blocks li').count() >= 3, 'recommended drill landed in the session');
    await page.locator('[data-pick]').first().click();
    await page.locator('[data-pick]').nth(3).click();
    const totalText = await page.locator('#s-total').innerText();
    ok(/of 90 min/.test(totalText), `budget shown: ${totalText}`);
    await page.fill('#s-budget', '30'); await page.locator('#s-budget').dispatchEvent('change');
    ok((await page.locator('#s-total').innerText()).includes('over budget'), 'over-budget warning');
    const [dl] = await Promise.all([page.waitForEvent('download'), page.click('#s-html')]);
    const p1 = await dl.path(); const html = fs.readFileSync(p1, 'utf8');
    ok(dl.suggestedFilename().endsWith('.html') && html.includes('DEMO DATA') && html.includes('<svg'), `HTML export ${dl.suggestedFilename()} (${html.length} B) has DEMO label + drill diagram`);
    const [dl2] = await Promise.all([page.waitForEvent('download'), page.click('#s-md')]);
    const md = fs.readFileSync(await dl2.path(), 'utf8');
    ok(md.startsWith('# ') && md.includes('| Time | Block |') && md.includes('DEMO DATA'), 'Markdown export has table + DEMO label');
    if (SHOTS && name === 'desktop') { fs.writeFileSync(path.join(SHOTS, 'sample_session_plan_DEMO.html'), html); fs.writeFileSync(path.join(SHOTS, 'sample_session_plan_DEMO.md'), md); }
    await page.evaluate(() => { document.getElementById('printable').innerHTML = ''; });
    await page.evaluate(() => { window.print = () => {}; });
    await page.click('#s-print');
    await page.emulateMedia({ media: 'print' });
    ok(await page.locator('#printable').isVisible() && !(await page.locator('main').isVisible()), 'print view shows only the plan');
    await page.emulateMedia({ media: 'screen' });
    ok(!(await overflow()), 'no horizontal overflow on session page');
    await shot('session');

    // season
    await page.goto(FILE + '#/season');
    const wk = await page.locator('#weeks li').count();
    ok(wk === 12, `season plan: ${wk} weeks`);
    ok(await page.locator('#weeks li:has-text("Review + re-assessment")').count() >= 1, 'review weeks present');
    await page.fill('#se-w', '16'); await page.locator('#se-w').dispatchEvent('change');
    ok(await page.locator('#weeks li').count() === 16, 'season length editable');
    const [dl3] = await Promise.all([page.waitForEvent('download'), page.click('#se-md')]);
    ok(dl3.suggestedFilename().endsWith('.csv'), 'season CSV export');
    ok(!(await overflow()), 'no horizontal overflow on season page');
    await shot('season');

    // unknown routes
    await page.goto(FILE + '#/player/NOPE');
    ok((await page.locator('.empty').innerText()).includes('not found'), 'unknown player empty state');
    ok(errors.length === 0, `0 console errors (${errors.join(' | ')})`);
    await ctx.close();
  }
  await browser.close();
  console.log(`\n${pass} passed, ${fail} failed`);
  process.exit(fail ? 1 : 0);
})();
