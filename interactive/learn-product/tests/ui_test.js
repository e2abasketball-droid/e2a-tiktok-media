// UI test: NODE_PATH=$(npm root -g) node interactive/learn-product/tests/ui_test.js [screenshot_dir]
const { chromium } = require('playwright');
const path = require('path');
const FILE = 'file://' + path.resolve(__dirname, '..', 'dist', 'e2a-learn-product.html');
const SHOTS = process.argv[2] || null;
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) { pass++; console.log('  ok  ' + m); } else { fail++; console.log('  FAIL ' + m); } };

(async () => {
  const browser = await chromium.launch();
  for (const [name, w, h] of [['desktop', 1366, 900], ['tablet', 820, 1180], ['mobile', 390, 844]]) {
    console.log(`# ${name}`);
    const ctx = await browser.newContext({ viewport: { width: w, height: h } });
    const page = await ctx.newPage();
    const errors = [];
    page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
    page.on('pageerror', (e) => errors.push(String(e)));
    const overflow = () => page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    const shot = async (n) => { if (SHOTS) await page.screenshot({ path: path.join(SHOTS, `product_${name}_${n}.png`), fullPage: true }); };
    await page.goto(FILE);
    ok(await page.locator('article[data-product]').count() === 4, 'product chooser: 4 products');
    ok((await page.locator('.proto').innerText()).includes('NOT FOR SALE'), 'prototype badge');
    ok(!(await overflow()), 'no overflow on chooser');
    await shot('chooser');
    await page.click('article[data-product=coaches] a.btn.ghost');
    await page.waitForSelector('main code', { timeout: 5000 }).catch(() => {});
    ok(await page.locator('main code').count() >= 3, 'product detail cites repo paths');
    ok((await page.locator('main').innerText()).includes('developer-weeks'), 'effort estimate shown');
    if (name === 'desktop') await shot('detail_coaches');

    // onboarding: player, Foundation, guards, U14, goals offense + defense
    await page.goto(FILE + '#/start');
    await page.evaluate(() => localStorage.clear()); await page.reload();
    ok(await page.locator('#next').isDisabled(), 'continue disabled until a role is chosen');
    await page.check('input[name=role][value=player]'); await page.click('#next');
    await page.check('input[name=level][value=Foundation]'); await page.click('#next');
    await page.check('input[name=position][value=guards]'); await page.check('input[name=age][value=U14]'); await page.click('#next');
    await page.check('input[name=goal][value=offense]'); await page.check('input[name=goal][value=defense]');
    ok((await page.locator('#gn').innerText()) === '2 selected', 'goal counter');
    await page.click('#next');
    const ids = await page.locator('#path li[data-lesson]').evaluateAll((x) => x.map((e) => e.dataset.lesson));
    ok(ids.length >= 2, `personal path from real lessons: ${ids.join(', ')}`);
    const levels = await page.locator('#path li[data-lesson] .tag:first-of-type').allInnerTexts();
    ok(!levels.includes('Advanced'), `U14 Foundation path has no Advanced lesson (${levels.join(', ')})`);
    ok(await page.locator('#path .why').count() >= ids.length, 'every step explains why');
    ok(ids.indexOf('E2AL-016') < 0 || ids.indexOf('E2AL-020') < 0 || ids.indexOf('E2AL-016') < ids.indexOf('E2AL-020'), 'prerequisite 016 before 020 when both present');
    await shot('path_player');
    await page.reload();
    ok(await page.locator('#path li').count() >= 2, 'path survives reload');

    // coach advanced -> different path
    await page.click('#restart');
    await page.check('input[name=role][value=coach]'); await page.click('#next');
    await page.check('input[name=level][value=Advanced]'); await page.click('#next');
    await page.check('input[name=age][value=Senior]'); await page.click('#next');
    await page.check('input[name=goal][value=pnr]'); await page.click('#next');
    const ids2 = await page.locator('#path li[data-lesson]').evaluateAll((x) => x.map((e) => e.dataset.lesson));
    ok(ids2.includes('E2AL-004') || ids2.includes('E2AL-003'), `advanced coach PnR path: ${ids2.join(', ')}`);
    ok(JSON.stringify(ids2) !== JSON.stringify(ids), 'different answers give a different path');
    ok((await page.locator('#path').innerText()).includes('Plan your first session'), 'coach path ends with a coach tool step');
    if (name === 'desktop') await shot('path_coach');

    // deep link from product card
    await page.click('#restart');
    await page.goto(FILE + '#/start/teams');
    ok(await page.locator('.steps li[aria-current=step]').innerText().then((t) => t.startsWith('2.')), 'club deep link skips the role step');

    // pricing
    await page.goto(FILE + '#/pricing');
    const txt = await page.locator('main').innerText();
    ok(txt.includes('PROTOTYPE – NO REAL PRICES – NOT FOR SALE'), 'pricing banner');
    ok(!/[$€£]|\d+\s*\/\s*(mo|month|year)/i.test(txt), 'no amounts or currencies on the pricing page');
    ok(await page.locator('article[data-tier]').count() === 4, '4 tiers');
    ok(await page.locator('article[data-tier] button:disabled').count() === 4, 'all buy buttons disabled');
    ok(!(await overflow()), 'no overflow on pricing');
    await shot('pricing');
    ok(errors.length === 0, `0 console errors (${errors.join(' | ')})`);
    await ctx.close();
  }
  await browser.close();
  console.log(`\n${pass} passed, ${fail} failed`);
  process.exit(fail ? 1 : 0);
})();
