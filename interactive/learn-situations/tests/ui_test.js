// Playwright UI test for dist/e2a-learn-situations.html
//   NODE_PATH=$(npm root -g) node interactive/learn-situations/tests/ui_test.js [screenshot dir]
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const FILE = 'file://' + path.resolve(__dirname, '..', 'dist', 'e2a-learn-situations.html');
const SHOTS = process.argv[2];
const assert = (c, m) => { if (!c) { throw new Error('ASSERT: ' + m); } console.log('ok  ', m); };

(async () => {
  const browser = await chromium.launch();
  const errors = [];
  for (const vp of [{ name: 'desktop', width: 1280, height: 900 }, { name: 'mobile', width: 390, height: 844, isMobile: true, hasTouch: true }]) {
    const ctx = await browser.newContext({ viewport: { width: vp.width, height: vp.height }, isMobile: !!vp.isMobile, hasTouch: !!vp.hasTouch });
    const page = await ctx.newPage();
    page.on('console', (m) => { if (m.type() === 'error') errors.push(`${vp.name}: ${m.text()}`); });
    page.on('pageerror', (e) => errors.push(`${vp.name}: ${e.message}`));
    await page.goto(FILE);
    const n = await page.locator('#list .card').count();
    const doc = await page.evaluate(() => window.__E2A_SIT__.DOC.situations.map((s) => ({ id: s.id, pause: s.pause_t, n: s.choices.length, q: s.choices.map((c) => c.quality) })));
    assert(n === doc.length && n >= 5, `${vp.name}: ${n} situation cards`);
    if (SHOTS) await page.screenshot({ path: path.join(SHOTS, `${vp.name}-home.png`), fullPage: true });
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    assert(!overflow, `${vp.name}: no horizontal overflow (home)`);
    const list = vp.name === 'desktop' ? doc : doc.slice(0, 2);
    for (const [k, s] of list.entries()) {
      await page.click(`#card-${s.id}`);
      // 1 watch -> 2 stops at the decision frame
      await page.waitForFunction(() => window.__E2A_SIT__.state().phase === 'decide', null, { timeout: 30000 });
      const st = await page.evaluate(() => window.__E2A_SIT__.state());
      assert(Math.abs(st.t - s.pause) < 1e-6, `${vp.name}/${s.id}: paused exactly at the decision frame t=${st.t}`);
      const enabled = await page.locator('#choices button:enabled').count();
      assert(enabled === s.n, `${vp.name}/${s.id}: ${enabled} decision buttons enabled`);
      // scrubbing cannot peek past the decision before choosing
      await page.locator('#scrub').fill('1000');
      const st2 = await page.evaluate(() => window.__E2A_SIT__.state());
      assert(st2.t <= s.pause + 1e-6, `${vp.name}/${s.id}: no peeking past the decision (t=${st2.t.toFixed(2)})`);
      if (SHOTS && k < 3) await page.screenshot({ path: path.join(SHOTS, `${vp.name}-${s.id}-decision.png`), fullPage: vp.name === 'mobile' });
      // 3 choose (keyboard on desktop, tap on mobile): a non-best option first, then the best one
      const pick = s.q.findIndex((q) => q !== 'best');
      if (vp.name === 'desktop') await page.keyboard.press(String(pick + 1)); else await page.locator('#choices button').nth(pick).tap();
      const st3 = await page.evaluate(() => window.__E2A_SIT__.state());
      assert(st3.phase === 'outcome' && st3.playId.endsWith('-' + st3.chosen), `${vp.name}/${s.id}: outcome play ${st3.playId} loaded`);
      // 4 the outcome animates past the pause
      await page.waitForFunction((p) => window.__E2A_SIT__.state().t > p + 0.8, s.pause, { timeout: 15000 });
      assert(true, `${vp.name}/${s.id}: outcome animates beyond the pause`);
      // 5 why panel
      const why = await page.locator('#why').innerText();
      assert(/Why:/.test(why) && why.length > 60, `${vp.name}/${s.id}: why panel shown`);
      if (SHOTS && k < 3) { await page.waitForTimeout(1200); await page.screenshot({ path: path.join(SHOTS, `${vp.name}-${s.id}-outcome.png`), fullPage: vp.name === 'mobile' }); }
      // 6 compare all
      if (vp.name === 'desktop') await page.keyboard.press('c'); else await page.locator('#btnCompare').tap();
      const cells = await page.locator('#cmp canvas').count();
      assert(cells === s.n, `${vp.name}/${s.id}: compare view shows ${cells} outcomes`);
      await page.waitForTimeout(900);
      if (SHOTS && k < 3) await page.screenshot({ path: path.join(SHOTS, `${vp.name}-${s.id}-compare.png`), fullPage: true });
      const overflow2 = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
      assert(!overflow2, `${vp.name}/${s.id}: no horizontal overflow (player + compare)`);
      await page.locator('#back').click();
    }
    // progress in localStorage survives a reload
    await page.reload();
    const prog = await page.locator('#progress').innerText();
    assert(prog.startsWith(String(list.length) + '/'), `${vp.name}: progress persisted after reload (${prog})`);
    // keyboard accessibility: Tab reaches a card and Enter opens it
    await page.locator('#card-' + doc[0].id).focus();
    await page.keyboard.press('Enter');
    const vis = await page.evaluate(() => getComputedStyle(document.getElementById('play')).display);
    assert(vis === 'block', `${vp.name}: a focused card opens with Enter (keyboard)`);
    await ctx.close();
  }
  await browser.close();
  assert(errors.length === 0, `0 console errors (${errors.join(' | ')})`);
  console.log('UI TEST OK');
})().catch((e) => { console.error(e); process.exit(1); });
