// E2A Basketball IQ V03 UI test (Playwright). Run: NODE_PATH=$(npm root -g) node interactive/learn-iq/tests/ui_test.js [shotsDir]
// Every mode at 1280x900 (mouse) and 390x844 (touch emulation): 0 console errors, answer flow, drag with touch,
// daily challenge stable, review queue, no horizontal overflow.
const path = require('path');
const { chromium } = require('playwright');
const FILE = 'file://' + path.resolve(__dirname, '..', 'dist', 'e2a-learn-iq.html');
const SHOTS = process.argv[2] || null;
const MODES = ['wwyd', 'find', 'defense', 'pnr', 'pass', 'spacing', 'coach', 'predict'];
let failures = 0;
const check = (cond, msg) => { if (!cond) { failures++; console.log('FAIL', msg); } else console.log('ok  ', msg); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function touchDrag(page, cdp, a, b) {
  const steps = 8;
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: a[0], y: a[1] }] });
  for (let i = 1; i <= steps; i++) {
    const x = a[0] + (b[0] - a[0]) * i / steps, y = a[1] + (b[1] - a[1]) * i / steps;
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x, y }] });
    await sleep(20);
  }
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
}

async function run(width, height, mobile) {
  const tag = mobile ? 'm390' : 'd1280';
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width, height }, hasTouch: mobile, isMobile: mobile, deviceScaleFactor: mobile ? 2 : 1 });
  const page = await ctx.newPage();
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(FILE);
  await page.waitForFunction(() => window.E2AIQ && window.E2AIQ.count > 0);
  const count = await page.evaluate(() => window.E2AIQ.count);
  check(count >= 60, `${tag}: ${count} situations loaded`);
  const cdp = mobile ? await ctx.newCDPSession(page) : null;
  const tap = async (xy) => { if (mobile) await page.touchscreen.tap(xy[0], xy[1]); else await page.mouse.click(xy[0], xy[1]); };
  if (SHOTS) await page.screenshot({ path: path.join(SHOTS, `${tag}-home.png`), fullPage: true });

  for (const mode of MODES) {
    await page.click('#tabHome');
    await page.click(`#mode-${mode}`);
    await page.waitForFunction(() => window.E2AIQ.item());
    // play the stem for a moment, then jump to the decision
    await page.click('#btnPlay'); await sleep(400);
    await page.evaluate(() => window.E2AIQ.skipToQuestion());
    await sleep(150);
    const q = await page.evaluate(() => window.E2AIQ.data());
    await page.locator('canvas#court').scrollIntoViewIfNeeded();
    if (SHOTS) await page.screenshot({ path: path.join(SHOTS, `${tag}-${mode}-question.png`), fullPage: !mobile });
    if (['wwyd', 'defense', 'coach', 'predict'].includes(mode)) {
      const wrongIdx = q.options.findIndex((o) => o.grade === 'wrong');
      await page.locator('#opts button').nth(wrongIdx).click();
      await sleep(250);
      const ph = await page.evaluate(() => window.E2AIQ.phase());
      check(ph === 'ghost', `${tag} ${mode}: wrong pick shows the hypothetical overlay (phase ${ph})`);
      if (SHOTS) await page.screenshot({ path: path.join(SHOTS, `${tag}-${mode}-ghost.png`), fullPage: !mobile });
    } else if (mode === 'pnr') {
      await page.locator('#opts button', { hasText: new RegExp('^\\d' + (q.coverage === 'ice' ? 'ICE' : q.coverage === 'level' ? 'At the level' : q.coverage), 'i') }).first().click();
      await sleep(200);
    } else if (mode === 'find') {
      await tap(await page.evaluate(([x, y]) => window.E2AIQ.court(x, y), q.answer.xy));
      await sleep(200);
      const txt = await page.textContent('#fb');
      check(/You found it/.test(txt), `${tag} find: tap on the open player is accepted`);
    } else if (mode === 'pass') {
      const best = q.receivers.find((r) => r.grade === 'best');
      await tap(await page.evaluate(([x, y]) => window.E2AIQ.court(x, y), best.xy));
      await sleep(200);
      const txt = await page.textContent('#fb');
      check(/Best pass/.test(txt), `${tag} pass: tapping the play's receiver is graded best`);
    } else if (mode === 'spacing') {
      for (const m of q.movers) {
        const a = await page.evaluate(([x, y]) => window.E2AIQ.court(x, y), m.start);
        const b = await page.evaluate(([x, y]) => window.E2AIQ.court(x, y), m.ref);
        if (mobile) await touchDrag(page, cdp, a, b);
        else { await page.mouse.move(a[0], a[1]); await page.mouse.down(); await page.mouse.move(b[0], b[1], { steps: 8 }); await page.mouse.up(); }
      }
      await page.click('#btnCheck'); await sleep(200);
      const txt = await page.textContent('#fb');
      const sc = +(txt.match(/Spacing score (\d+)/) || [0, 0])[1];
      check(sc >= 90, `${tag} spacing: drag ${mobile ? 'with touch' : 'with mouse'} to the reference spots scores ${sc}`);
    }
    await sleep(500);
    const fb = await page.textContent('#fb');
    check(fb.length > 40 && /Source: E2AL-/.test(fb), `${tag} ${mode}: feedback with source shown`);
    if (mode === 'pnr' && q.follow) {
      await page.waitForFunction(() => window.E2AIQ.phase() === 'question2', null, { timeout: 8000 }).catch(() => {});
      check(await page.evaluate(() => window.E2AIQ.phase()) === 'question2', `${tag} pnr: follow-up read asked`);
    }
    if (SHOTS) await page.screenshot({ path: path.join(SHOTS, `${tag}-${mode}-answer.png`), fullPage: !mobile });
    check(await page.evaluate(() => !document.getElementById('btnNext').disabled), `${tag} ${mode}: Next enabled after answering`);
  }

  // pick and roll with a follow-up read: coverage right, follow-up wrong -> hypothetical overlay, then the real play
  await page.evaluate(() => window.E2AIQ.start('ids', ['PR-04-hedge-late']));
  await page.waitForFunction(() => window.E2AIQ.item() === 'PR-04-hedge-late');
  await page.evaluate(() => window.E2AIQ.skipToQuestion()); await sleep(150);
  await page.locator('#opts button', { hasText: 'Hedge' }).first().click();
  await page.waitForFunction(() => window.E2AIQ.phase() === 'question2', null, { timeout: 10000 }).catch(() => {});
  check(await page.evaluate(() => window.E2AIQ.phase()) === 'question2', `${tag} pnr: follow-up read asked after the coverage`);
  const fq = await page.evaluate(() => window.E2AIQ.data().follow);
  await page.locator('#opts button').nth(fq.options.findIndex((o) => o.grade === 'wrong')).click(); await sleep(250);
  check(await page.evaluate(() => window.E2AIQ.phase()) === 'ghost', `${tag} pnr: wrong follow-up shows the hypothetical overlay`);
  if (SHOTS) await page.screenshot({ path: path.join(SHOTS, `${tag}-pnr-follow-ghost.png`), fullPage: !mobile });
  await sleep(2600);
  check(await page.evaluate(() => window.E2AIQ.phase()) === 'resolve', `${tag} pnr: the real play resumes after the overlay`);

  // keyboard: find mode with Tab + Enter
  if (!mobile) {
    await page.evaluate(() => window.E2AIQ.start('ids', ['FA-04-corner-help']));
    await page.waitForFunction(() => window.E2AIQ.item() === 'FA-04-corner-help');
    await page.evaluate(() => window.E2AIQ.skipToQuestion()); await sleep(100);
    await page.focus('#court');
    const fa = await page.evaluate(() => window.E2AIQ.data());
    const order = fa.openness.map((o) => o.id);
    const offense = ['O1', 'O2', 'O3', 'O4', 'O5'];
    const k = offense.indexOf(fa.answer.player);
    for (let i = 0; i <= k; i++) await page.keyboard.press('ArrowRight');
    await page.keyboard.press('Enter'); await sleep(150);
    check(/You found it/.test(await page.textContent('#fb')), `${tag} keyboard: arrows + Enter answer Find the Advantage (${order[0]})`);
  }

  // daily challenge: deterministic by date, survives a reload, differs between dates
  const d1 = await page.evaluate(() => window.E2AIQ.dailyIds('2026-12-20'));
  await page.reload(); await page.waitForFunction(() => window.E2AIQ && window.E2AIQ.count > 0);
  const d2 = await page.evaluate(() => window.E2AIQ.dailyIds('2026-12-20'));
  const d3 = await page.evaluate(() => window.E2AIQ.dailyIds('2026-12-21'));
  check(d1.length === 5 && JSON.stringify(d1) === JSON.stringify(d2), `${tag} daily challenge stable: ${d1.join(',')}`);
  check(JSON.stringify(d1) !== JSON.stringify(d3), `${tag} daily challenge changes with the date`);

  // review queue: the wrong picks above are due now and the review session serves them
  const st = await page.evaluate(() => window.E2AIQ.state());
  const missed = Object.keys(st.srs).filter((k) => st.srs[k].box === 0);
  check(missed.length >= 1, `${tag} review queue holds ${missed.length} missed item(s)`);
  await page.click('#tabHome'); await page.click('#startReview');
  await page.waitForFunction(() => window.E2AIQ.item());
  const rid = await page.evaluate(() => window.E2AIQ.item());
  check(missed.includes(rid), `${tag} review session serves a missed item (${rid})`);
  // answer it right: it leaves the due list
  await page.evaluate(() => window.E2AIQ.skipToQuestion()); await sleep(150);
  const rq = await page.evaluate(() => window.E2AIQ.data());
  if (rq.options) { await page.locator('#opts button').nth(rq.options.findIndex((o) => o.grade === 'best')).click(); await sleep(200);
    const st2 = await page.evaluate(() => window.E2AIQ.state());
    check(st2.srs[rid].box === 1 && st2.srs[rid].due > Date.now(), `${tag} correct review answer schedules ${rid} later (box 1)`); }
  await page.click('#tabStats'); await sleep(100);
  check((await page.locator('#conceptTable tbody tr').count()) > 0, `${tag} stats per concept rendered`);
  if (SHOTS) await page.screenshot({ path: path.join(SHOTS, `${tag}-stats.png`), fullPage: true });
  await page.click('#tabReview'); await sleep(100);
  if (SHOTS) await page.screenshot({ path: path.join(SHOTS, `${tag}-review.png`), fullPage: true });
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
  check(!overflow, `${tag} no horizontal overflow`);
  check(errors.length === 0, `${tag} console errors: ${errors.length} ${errors.slice(0, 3).join(' | ')}`);
  await browser.close();
}

(async () => {
  await run(1280, 900, false);
  await run(390, 844, true);
  console.log(failures ? `UI TEST FAILED (${failures})` : 'UI TEST OK');
  process.exit(failures ? 1 : 0);
})();
