// E2A Learn site V005: Playwright UI suite.
// Usage: NODE_PATH=$(npm root -g) node interactive/learn-site/tests/ui.test.js --real dist.html --fixture fixture.html [--shots DIR]
// Checks every route on mobile (390x844) and desktop (1280x800): 0 console errors, 0 network requests, no horizontal
// overflow, exactly one h1, landmarks; placeholder labels visible; keyboard navigation; full user journey
// (enter -> level -> lesson -> video placeholder -> resources -> check -> plan -> evaluation -> result -> DEMO certificate)
// plus the fail path (no attempt entitlement, failed attempt => no certificate).
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const REAL = path.resolve(arg('--real', path.join(__dirname, '..', 'dist', 'e2a-learn-site.html')));
const FIX = path.resolve(arg('--fixture', '/tmp/v005_site_fx/fixture.html'));
const SHOTS = arg('--shots', null);
const VPS = { mobile: { width: 390, height: 844 }, desktop: { width: 1280, height: 800 } };
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) { pass++; } else { fail++; console.log('FAIL', m); } };

async function open(browser, file, vp) {
  const ctx = await browser.newContext({ viewport: vp, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  const click0 = page.click.bind(page);
  page.click = async (sel, o) => { await click0(sel, o); await page.waitForTimeout(70); };
  page._errors = []; page._requests = [];
  page.on('console', (m) => { if (m.type() === 'error') page._errors.push(m.text()); });
  page.on('pageerror', (e) => page._errors.push(String(e)));
  page.on('request', (r) => { if (!r.url().startsWith('file://') && !r.url().startsWith('data:')) page._requests.push(r.url()); });
  await page.goto('file://' + file);
  return { ctx, page };
}
const go = async (page, hash) => { await page.evaluate((h) => { location.hash = h; }, hash); await page.waitForTimeout(60); };
async function shot(page, name) { if (SHOTS) { fs.mkdirSync(SHOTS, { recursive: true }); await page.screenshot({ path: path.join(SHOTS, name + '.png'), fullPage: false }); } }

async function checkRoute(page, hash, label) {
  await go(page, hash);
  const r = await page.evaluate(() => ({
    over: document.documentElement.scrollWidth - window.innerWidth,
    h1: document.querySelectorAll('h1').length,
    main: document.querySelector('main').textContent.trim().length,
    land: !!document.querySelector('header[role=banner]') && !!document.querySelector('main') && document.querySelectorAll('nav[aria-label]').length >= 2,
    unlabeled: [...document.querySelectorAll('input,select')].filter((e) => !e.labels?.length && !e.getAttribute('aria-label') && !e.closest('label')).length,
  }));
  ok(r.over <= 0, `${label} ${hash}: horizontal overflow ${r.over}px`);
  ok(r.h1 === 1, `${label} ${hash}: ${r.h1} h1`);
  ok(r.main > 20, `${label} ${hash}: empty main`);
  ok(r.land, `${label} ${hash}: landmarks`);
  ok(r.unlabeled === 0, `${label} ${hash}: ${r.unlabeled} unlabeled controls`);
}

const ROUTES = ['#/', '#/learn', '#/learn?level=L2', '#/learn?cat=C', '#/learn?q=zone', '#/learn?q=zzzzqq', '#/level/L1', '#/level/L2', '#/level/L3',
  '#/lesson/E2AL-001', '#/lesson/E2AL-001?tab=resources', '#/lesson/E2AL-001?tab=check', '#/lesson/E2AL-002', '#/lesson/E2AL-002?tab=resources',
  '#/concept/spacing-drive-kick', '#/glossary', '#/glossary/drop-coverage', '#/certifications', '#/practice/A-SPACING-1', '#/progress', '#/account', '#/nope'];

async function answerAll(page, correct) {
  for (let guard = 0; guard < 30; guard++) {
    const info = await page.evaluate(() => { const c = document.querySelector('[data-qid]'); return c ? { id: c.dataset.qid } : null; });
    if (!info) break;
    const q = await page.evaluate((id) => { const q = window.__site.Q[id]; return { type: q.type, correct: q.options.map((o) => o.correct) }; }, info.id);
    if (q.type === 'order') {
      // bubble-sort with the move buttons until the order is 0,1,2,...
      for (let n = 0; n < 10; n++) {
        const seq = await page.evaluate(() => { const s = window.__site.state(); const a = s.attempts.find((x) => !x.finished); const f = a.form[a.pos]; return Array.isArray(a.answers[f.id]) ? a.answers[f.id] : f.order; });
        const j = seq.findIndex((v, i) => i < seq.length - 1 && (correct ? v > seq[i + 1] : v < seq[i + 1]));
        if (j < 0) break;
        await page.click(`[data-mv="${j}"][data-d="1"]`);
      }
    } else if (q.type === 'multi') {
      const idx = q.correct.map((c, i) => ((c === correct) ? i : -1)).filter((i) => i >= 0);
      for (const i of idx) await page.click(`[data-oi="${i}"]`);
    } else {
      const i = q.correct.findIndex((c) => c === correct);
      await page.click(`[data-oi="${i}"]`);
    }
    const last = (await page.textContent('#nextQ')).includes('Submit');
    if (last) await page.evaluate(() => window.__site.ageLive(120));
    await page.click('#nextQ');
    await page.waitForTimeout(40);
    if (last) break;
  }
}

async function journey(browser, vpName) {
  const L = `journey/${vpName}`;
  const { ctx, page } = await open(browser, FIX, VPS[vpName]);
  // enter
  await shot(page, `${vpName}-01-home`);
  ok(await page.isVisible('#secLearn') && await page.isVisible('#secCert'), `${L}: two sections on home`);
  await page.click('#secLearn');
  ok((await page.textContent('h1')).trim() === 'Learn', `${L}: learn page`);
  await shot(page, `${vpName}-02-learn`);
  // choose a level -> find lessons
  await page.click('a.level-card[href="#/level/L2"]');
  ok((await page.textContent('h1')).includes('Intermediate'), `${L}: level page`);
  await shot(page, `${vpName}-03-level`);
  // a members lesson is locked on the free plan
  await page.click('a[data-lesson="E2AL-004"]');
  ok(await page.isVisible('text=Members only'), `${L}: members lesson locked on free plan`);
  // free demo lesson: video placeholder
  await go(page, '#/learn?level=L2');
  await page.fill('#fq', 'zone');
  await page.waitForTimeout(350);
  ok((await page.$$('#lessonList a')).length >= 1, `${L}: search finds lessons`);
  await go(page, '#/lesson/E2AL-001');
  ok(await page.isVisible('text=Private master: not hosted yet'), `${L}: placeholder label visible`);
  const chN = await page.$$eval('[data-ch]', (b) => b.length);
  ok(chN >= 5, `${L}: real chapters listed (${chN})`);
  ok(await page.isVisible('.player .dur'), `${L}: duration shown`);
  await page.click('[data-ch="0"]');
  ok(await page.evaluate(() => (window.__site.state().watched['E2AL-001'] || []).includes(0)), `${L}: chapter progress saved`);
  await shot(page, `${vpName}-04-lesson-video`);
  // resources
  await page.click('#tab-resources');
  await page.waitForTimeout(60);
  ok(await page.isVisible('.drill-svg svg'), `${L}: drill diagram visible`);
  ok((await page.$$('a.chip[href^="#/glossary/"]')).length > 0, `${L}: glossary links`);
  await shot(page, `${vpName}-05-lesson-resources`);
  await page.click('a.chip[href^="#/glossary/"]');
  ok(page.url().includes('#/glossary/'), `${L}: glossary link works`);
  await page.goBack(); await page.waitForTimeout(80);
  // check
  await go(page, '#/lesson/E2AL-001?tab=check');
  await page.click('.opt[data-k="0"][data-i="1"]');
  ok((await page.textContent('#checkScore')).startsWith('1/5'), `${L}: lesson check answered`);
  await shot(page, `${vpName}-06-lesson-check`);
  // mark complete -> progress
  await go(page, '#/lesson/E2AL-001');
  await page.click('#markDone');
  await go(page, '#/progress');
  ok((await page.textContent('#kLessons')).trim() === '1', `${L}: progress counts the lesson`);
  // certifications: no attempt on the free plan
  await go(page, '#/exam/EX-L1');
  ok(await page.isVisible('text=You need a certification attempt'), `${L}: gate without entitlement`);
  // account: switch plan (DEMO) -> L1 attempt
  await go(page, '#/account');
  await shot(page, `${vpName}-07-account`);
  await page.click('[data-plan="learn_annual"]');
  ok((await page.textContent('#planBadge')).includes('annual'), `${L}: plan badge`);
  ok((await page.textContent('#entTable')).includes('CERT_ATTEMPT'), `${L}: entitlement table`);
  // members lesson now unlocked
  await go(page, '#/lesson/E2AL-004');
  ok(await page.isVisible('text=Private master: not hosted yet'), `${L}: members lesson unlocked after plan`);
  // practice
  await go(page, '#/practice/A-SPACING-1');
  await page.click('[data-pi="0"]');
  ok(await page.isVisible('#next'), `${L}: practice feedback`);
  // evaluation L1 -> pass
  await go(page, '#/certifications');
  await shot(page, `${vpName}-08-certifications`);
  await go(page, '#/exam/EX-L1');
  await page.click('#startExam');
  await shot(page, `${vpName}-09-exam`);
  await answerAll(page, true);
  await page.waitForTimeout(100);
  ok((await page.textContent('#verdict')).trim() === 'Passed', `${L}: exam passed`);
  await shot(page, `${vpName}-10-result`);
  await page.click('#toCert');
  ok(await page.isVisible('#certificate'), `${L}: certificate shown`);
  ok((await page.textContent('#certificate')).includes('DEMO – NOT VALID'), `${L}: DEMO stamp`);
  ok((await page.textContent('#certificate')).includes('fictitious'), `${L}: fictitious name`);
  ok((await page.textContent('#certificate')).includes('Not an official'), `${L}: disclaimer`);
  await shot(page, `${vpName}-11-certificate`);
  // fail path: L2 needs an attempt; add a DEMO attempt pack, answer wrong -> not passed, no certificate
  await go(page, '#/exam/EX-L2');
  ok(await page.isVisible('text=You need a certification attempt'), `${L}: L2 gate (no L2 attempt)`);
  await go(page, '#/account');
  await page.click('[data-addpack]');
  await go(page, '#/exam/EX-L2');
  await page.click('#startExam');
  await answerAll(page, false);
  await page.waitForTimeout(100);
  ok((await page.textContent('#verdict')).trim() === 'Not passed', `${L}: failed attempt`);
  ok(!(await page.$('#toCert')), `${L}: no certificate link when failed`);
  const failedId = await page.evaluate(() => window.__site.state().attempts.find((a) => a.level === 'L2').id);
  await go(page, '#/certificate/' + failedId);
  ok(await page.isVisible('text=No certificate'), `${L}: failed attempt has no certificate`);
  // retake rule blocks immediately
  await go(page, '#/exam/EX-L2');
  ok(await page.isVisible('text=Retake rule'), `${L}: retake wait enforced`);
  await go(page, '#/progress');
  ok((await page.textContent('#kCerts')).trim() === '1', `${L}: 1 certificate in progress`);
  await shot(page, `${vpName}-12-progress`);
  // persistence across reload
  await page.reload(); await page.waitForTimeout(100);
  ok(await page.evaluate(() => window.__site.state().plan) === 'learn_annual', `${L}: state persisted`);
  ok(page._errors.length === 0, `${L}: console errors ${page._errors.join(' | ')}`);
  ok(page._requests.length === 0, `${L}: network requests ${page._requests.join(' ')}`);
  await ctx.close();
}

async function keyboard(browser) {
  const { ctx, page } = await open(browser, REAL, VPS.desktop);
  await page.keyboard.press('Tab');
  ok(await page.evaluate(() => document.activeElement.className) === 'skip', 'keyboard: first Tab = skip link');
  await page.keyboard.press('Enter');
  ok(await page.evaluate(() => document.activeElement.id) === 'main', 'keyboard: skip link focuses main');
  // tab until the Learn section link, press Enter
  await page.evaluate(() => document.querySelector('.brand').focus());
  let found = false;
  for (let i = 0; i < 6 && !found; i++) { await page.keyboard.press('Tab'); found = await page.evaluate(() => document.activeElement.getAttribute('href') === '#/learn'); }
  ok(found, 'keyboard: reach Learn link');
  await page.keyboard.press('Enter'); await page.waitForTimeout(80);
  ok(page.url().endsWith('#/learn'), 'keyboard: Enter opens Learn');
  ok(await page.evaluate(() => document.activeElement.tagName) === 'H1', 'keyboard: focus moves to h1 on navigation');
  await go(page, '#/lesson/E2AL-001');
  await page.focus('#tab-video');
  await page.keyboard.press('ArrowRight'); await page.waitForTimeout(80);
  ok(page.url().includes('tab=resources'), 'keyboard: arrow keys switch lesson tabs');
  const ring = await page.evaluate(() => { const el = document.querySelector('#tab-resources'); el.focus(); return getComputedStyle(el).outlineStyle; });
  ok(ring !== 'none', 'keyboard: visible focus ring');
  ok(page._errors.length === 0, `keyboard: console errors ${page._errors.join(' | ')}`);
  await ctx.close();
}

async function realBuild(browser) {
  for (const [vpName, vp] of Object.entries(VPS)) {
    const { ctx, page } = await open(browser, REAL, vp);
    for (const r of ROUTES) await checkRoute(page, r, `real/${vpName}`);
    const firstExam = await page.evaluate(() => window.__site.data.exams[0].id);
    await checkRoute(page, '#/exam/' + firstExam, `real/${vpName}`);
    // labelled states for the real (partial) build
    await go(page, '#/account');
    const src = await page.textContent('#sources');
    ok(src.includes('registry') && src.includes('lesson_packs'), `real/${vpName}: data-source table`);
    const D = await page.evaluate(() => window.__site.data);
    const free = D.lessons.find((l) => l.access === 'FREE_DEMO' && l.video.state === 'PRIVATE_MASTER_NOT_HOSTED');
    if (free) { await go(page, '#/lesson/' + free.id); ok(await page.isVisible('text=Private master: not hosted yet'), `real/${vpName}: placeholder label`); await shot(page, `real-${vpName}-lesson`); }
    const planned = D.lessons.find((l) => l.video.state === 'NOT_RENDERED' && l.access === 'FREE_DEMO');
    if (planned) { await go(page, '#/lesson/' + planned.id); ok(await page.isVisible('text=Not rendered yet'), `real/${vpName}: not-rendered label`); }
    const locked = D.lessons.find((l) => l.access === 'MEMBERS');
    if (locked) { await go(page, '#/lesson/' + locked.id); ok(await page.isVisible('text=Members only'), `real/${vpName}: members lock`); }
    await go(page, '#/certifications');
    if (D.sources.bank.state !== 'loaded') ok(await page.isVisible('text=Question bank not loaded'), `real/${vpName}: bank empty state labelled`);
    await shot(page, `real-${vpName}-certifications`);
    await go(page, '#/'); await shot(page, `real-${vpName}-home`);
    await go(page, '#/learn'); await shot(page, `real-${vpName}-learn`);
    ok(page._errors.length === 0, `real/${vpName}: console errors ${page._errors.slice(0, 3).join(' | ')}`);
    ok(page._requests.length === 0, `real/${vpName}: network requests ${page._requests.join(' ')}`);
    await ctx.close();
  }
}

async function fixtureRoutes(browser) {
  for (const [vpName, vp] of Object.entries(VPS)) {
    const { ctx, page } = await open(browser, FIX, vp);
    for (const r of ROUTES.concat(['#/exam/EX-L1', '#/exam/EX-L3', '#/lesson/E2AL-N01'])) await checkRoute(page, r, `fixture/${vpName}`);
    await go(page, '#/lesson/E2AL-N01');
    ok(await page.isVisible('text=Members only') || await page.isVisible('text=Not rendered yet'), `fixture/${vpName}: planned lesson labelled`);
    ok(page._errors.length === 0, `fixture/${vpName}: console errors ${page._errors.slice(0, 3).join(' | ')}`);
    await ctx.close();
  }
}

async function corrupt(browser) {
  const { ctx, page } = await open(browser, REAL, VPS.mobile);
  await page.evaluate(() => localStorage.setItem('e2a_learn_site_v1', '{broken'));
  await page.reload(); await page.waitForTimeout(80);
  ok(await page.evaluate(() => window.__site.state().plan) === 'free', 'corrupt storage starts fresh');
  ok(page._errors.length === 0, 'corrupt storage: no console errors');
  await ctx.close();
}

(async () => {
  const browser = await chromium.launch();
  try {
    await realBuild(browser);
    await fixtureRoutes(browser);
    await journey(browser, 'mobile');
    await journey(browser, 'desktop');
    await keyboard(browser);
    await corrupt(browser);
  } catch (e) { fail++; console.log('FAIL exception', e); }
  await browser.close();
  console.log(`UI suite: ${pass} passed, ${fail} failed`);
  process.exit(fail ? 1 : 0);
})();
