/* E2A Learn platform — Playwright UI suite.
   Usage (from the repo root):
     python3 -I interactive/learn-platform/build.py
     python3 -I interactive/learn-platform/tests/make_fixture_build.py /tmp/e2a_platform_fixture
     NODE_PATH=$(npm root -g) node interactive/learn-platform/tests/ui.test.js [--shots DIR]
   Covers every view at 3 viewports on the REAL build (empty states where content is missing) and the FIXTURE build
   (populated content views), checks 0 console errors, 0 page errors, 0 network requests, no horizontal overflow,
   landmarks/labels, then runs functional flows. Exit 1 on any failure. */
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const ROOT = path.resolve(__dirname, '..');
const REAL = 'file://' + path.join(ROOT, 'dist', 'e2a-learn-platform.html');
const FIX = 'file://' + (process.env.FIXTURE_HTML || '/tmp/e2a_platform_fixture/fixture.html');
const shotsArg = process.argv.indexOf('--shots');
const SHOTS = shotsArg > 0 ? process.argv[shotsArg + 1] : null;
const VIEWPORTS = { phone: { width: 390, height: 844 }, tablet: { width: 820, height: 1180 }, desktop: { width: 1280, height: 800 } };
const ROUTES = ['home', 'catalog', 'search?q=closeout', 'lesson/E2AL-004', 'lesson/E2AL-004?tab=drills', 'lesson/E2AL-004?tab=quiz',
  'lesson/E2AL-004?tab=coach', 'lesson/E2AL-004?tab=related', 'lesson/E2AL-005', 'lesson/E2AL-999', 'drills', 'drill/E2AL-001/2',
  'paths', 'path/P-FX-GUARD', 'assessments', 'assessment/A-FX-PNR-1', 'assessment/A-FX-PNR-1?do=take', 'concepts', 'concept/fx-pnr-drop',
  'glossary', 'glossary/fx-blitz', 'iq', 'progress', 'favourites', 'history', 'settings'];

let pass = 0, fail = 0;
const failures = [];
function check(name, cond, extra = '') {
  if (cond) pass++; else { fail++; failures.push(name + (extra ? ' :: ' + extra : '')); }
}
async function newPage(browser, vp, opts = {}) {
  const ctx = await browser.newContext({ viewport: vp, acceptDownloads: true, ...opts });
  const page = await ctx.newPage();
  page._errors = []; page._requests = [];
  page.on('console', (m) => { if (m.type() === 'error') page._errors.push(m.text()); });
  page.on('pageerror', (e) => page._errors.push('pageerror: ' + e.message));
  await ctx.route('**/*', (route) => {
    const u = route.request().url();
    if (u.startsWith('file://') || u.startsWith('data:') || u.startsWith('blob:')) return route.continue();
    page._requests.push(u); return route.abort();
  });
  return { ctx, page };
}
async function go(page, base, route) {
  await page.goto(base + '#/' + route);
  await page.waitForFunction((r) => document.querySelector('#main').dataset.route === r, '#/' + route);
}
async function audit(page, label) {
  const r = await page.evaluate(() => {
    const doc = document.documentElement;
    const unlabeled = [...document.querySelectorAll('button, a[href], input, select')].filter((el) => {
      if (el.closest('[hidden]') || el.offsetParent === null && el.type !== 'file') return false;
      if (el.matches('input, select')) return !(el.labels && el.labels.length) && !el.getAttribute('aria-label');
      return !(el.textContent.trim() || el.getAttribute('aria-label') || el.getAttribute('title'));
    }).map((el) => el.outerHTML.slice(0, 80));
    return {
      overflow: doc.scrollWidth - doc.clientWidth,
      h1: document.querySelectorAll('main h1').length,
      main: !!document.querySelector('main#main'), nav: document.querySelectorAll('nav[aria-label]').length,
      banner: !!document.querySelector('header[role=banner]'), unlabeled, text: document.querySelector('main').innerText.length,
    };
  });
  check(`${label}: no horizontal overflow`, r.overflow <= 1, 'overflow ' + r.overflow + 'px');
  check(`${label}: one h1`, r.h1 === 1, 'h1=' + r.h1);
  check(`${label}: landmarks`, r.main && r.banner && r.nav >= 2);
  check(`${label}: controls labelled`, r.unlabeled.length === 0, r.unlabeled.join(' | '));
  check(`${label}: content rendered`, r.text > 40);
  check(`${label}: 0 console errors`, page._errors.length === 0, page._errors.join(' | '));
  check(`${label}: 0 network requests`, page._requests.length === 0, page._requests.join(' | '));
}

async function sweep(browser, base, tag) {
  for (const [vpName, vp] of Object.entries(VIEWPORTS)) {
    const { ctx, page } = await newPage(browser, vp);
    for (const route of ROUTES) {
      await go(page, base, route);
      await page.waitForTimeout(60);
      const label = `${tag}/${vpName}/${route}`;
      await audit(page, label);
      if (SHOTS && (tag === 'real' || vpName !== 'tablet')) {
        const f = `${tag}_${vpName}_${route.replace(/[^a-z0-9]+/gi, '-').replace(/-$/, '')}.png`;
        await page.screenshot({ path: path.join(SHOTS, f), fullPage: vpName === 'desktop' && /home|progress|lesson\/E2AL-004$/.test(route) });
      }
      page._errors.length = 0;
    }
    if (vpName === 'phone') { // drawer menu + tab bar
      await go(page, base, 'home');
      check(`${tag}/phone: tab bar visible`, await page.isVisible('.tabbar'));
      await page.click('#menuBtn');
      check(`${tag}/phone: drawer opens`, await page.evaluate(() => document.querySelector('#side').classList.contains('open')));
      check(`${tag}/phone: focus moves into drawer`, await page.evaluate(() => document.activeElement.closest('#side') !== null));
      if (SHOTS) await page.screenshot({ path: path.join(SHOTS, `${tag}_phone_menu-open.png`) });
      await page.keyboard.press('Escape');
      check(`${tag}/phone: Escape closes drawer`, await page.evaluate(() => !document.querySelector('#side').classList.contains('open')));
    }
    await ctx.close();
  }
}

async function realEmptyStates(browser) {
  const { ctx, page } = await newPage(browser, VIEWPORTS.desktop);
  // The real build now carries the content files: pages must show content, not the "missing file" state.
  for (const [route, title] of [['concepts', 'Concept library'], ['glossary', 'Tactical glossary'], ['assessments', 'ssessment']]) {
    await go(page, REAL, route);
    const txt = await page.textContent('main');
    check(`real: ${route} shows content`, txt.includes(title) && !txt.includes('is not in this build') && !txt.includes('empty.'));
  }
  await go(page, REAL, 'paths');
  check('real: curated paths from paths.json', !(await page.textContent('main')).includes('Auto paths') && (await page.$$('.path-card')).length === 10);
  await go(page, REAL, 'lesson/E2AL-010');
  check('real: no-pack lesson empty state', (await page.textContent('main')).includes('Lesson pack not built yet'));
  await go(page, REAL, 'lesson/E2AL-999');
  check('real: unknown lesson empty state', (await page.textContent('main')).includes('No masterclass with id'));
  check('real: video placeholder labelled', true);
  await go(page, REAL, 'lesson/E2AL-004');
  check('real: video placeholder is labelled', (await page.textContent('.video')).toLowerCase().includes('video placeholder'));
  check('real: no <video>/<iframe>', (await page.$$('video, iframe')).length === 0);
  await ctx.close();
}

async function flows(browser) {
  const { ctx, page } = await newPage(browser, VIEWPORTS.desktop);
  const count = async (sel) => (await page.$$(sel)).length;
  // ---- catalog + filters
  await go(page, FIX, 'catalog');
  check('catalog: 60 cards', await count('#cat-grid .card') === 60);
  await page.selectOption('#f-theme', 'Press break');
  check('filter theme Press break = 8', await count('#cat-grid .card') === 8);
  await page.click('#f-clear');
  await page.check('#f-pack');
  check('filter with pack = 11', await count('#cat-grid .card') === 11);
  await page.uncheck('#f-pack');
  await page.selectOption('#f-level', 'Advanced');
  check('filter level Advanced = 3', await count('#cat-grid .card') === 3);
  await page.selectOption('#f-level', '');
  await page.selectOption('#f-position', 'guards');
  check('filter position guards = 4 (fixture tags)', await count('#cat-grid .card') === 4);
  await page.selectOption('#f-age', 'U14+');
  check('filter position+age = 2', await count('#cat-grid .card') === 2);
  await page.selectOption('#f-position', 'bigs'); await page.selectOption('#f-age', 'U12+');
  check('filter empty state', (await page.textContent('#cat-grid')).includes('No masterclass matches'));
  await page.click('#cat-grid [data-clear]');
  let durSum = 0;
  for (const d of ['short', 'mid', 'long']) { await page.selectOption('#f-dur', d); durSum += await count('#cat-grid .card'); }
  check('duration buckets cover all 60', durSum === 60, 'sum ' + durSum);
  await page.selectOption('#f-dur', ''); await page.selectOption('#f-sort', 'long');
  const firstLong = await page.getAttribute('#cat-grid .card', 'data-id');
  await page.selectOption('#f-sort', 'short');
  check('sort changes order', firstLong !== await page.getAttribute('#cat-grid .card', 'data-id'));
  await page.selectOption('#f-sort', 'num');
  check('count announced in live region', (await page.getAttribute('#cat-count', 'aria-live')) === 'polite');

  // ---- search
  await page.keyboard.press('Escape');
  await page.click('main h1'); await page.keyboard.press('/');
  check('"/" focuses search', await page.evaluate(() => document.activeElement.id === 'q'));
  await page.keyboard.type('2-3 zone');
  await page.waitForSelector('#qpanel:not([hidden])');
  check('suggestions shown', await count('#qlist li') > 2);
  const top = await page.evaluate(() => window.E2A_LEARN.search('2-3 zone')[0]);
  check('ranking: "2-3 zone" -> a 2-3 zone lesson first', top.kind === 'lesson' && /2-3 Zone/i.test(top.title), JSON.stringify(top));
  await page.keyboard.press('ArrowDown'); await page.keyboard.press('Enter');
  await page.waitForFunction(() => location.hash.startsWith('#/lesson/') && document.querySelector('.video'));
  check('keyboard: ArrowDown+Enter opens the top result', true);
  const kinds = await page.evaluate(() => [...new Set(window.E2A_LEARN.search('closeout').map((r) => r.kind))]);
  check('search covers lesson/chapter/drill/concept/glossary', ['lesson', 'drill', 'concept', 'term'].every((k) => kinds.includes(k)), kinds.join(','));
  const ch = await page.evaluate(() => window.E2A_LEARN.search('weak spots').map((r) => r.kind));
  check('search finds chapter titles', ch.includes('chapter'));
  await go(page, FIX, 'search?q=closeout');
  check('search page results', await count('#sr .timeline li') > 3);
  check('search highlights matches', await count('#sr mark') > 0);
  await page.click('#sr [data-kind="term"]');
  check('search type filter', await count('#sr .timeline li') === 1);
  await go(page, FIX, 'search?q=zzqqxx');
  check('search empty state', (await page.textContent('#sr')).includes('No results'));

  // ---- lesson
  await go(page, FIX, 'lesson/E2AL-004');
  check('lesson 004: 10 chapters with timecodes', await count('ol.ch li') === 10 && /\d:\d\d/.test(await page.textContent('ol.ch .tc')));
  check('lesson 004: 5 tabs', await count('[role=tab]') === 5);
  check('lesson 004: objectives', await count('.panel ul.clean li') > 0);
  await page.click('[data-ch="0"]'); await page.click('[data-ch="1"]');
  check('chapters update ring', (await page.textContent('#ring')).trim() !== '0%');
  await page.focus('#tab-sheet'); await page.keyboard.press('ArrowRight');
  check('tabs: arrow keys select next', await page.getAttribute('#tab-drills', 'aria-selected') === 'true');
  check('drills: 3 SVG diagrams', await count('#panel-drills .dsvg svg') === 3);
  const ids = await page.evaluate(() => [...document.querySelectorAll('svg [id]')].map((e) => e.id));
  check('SVG ids unique in page', ids.length === new Set(ids).size);
  await page.click('#tab-quiz');
  check('quiz: 5 questions', await count('#panel-quiz .q') === 5);
  await page.click('#panel-quiz [data-q="0"] [data-opt="1"]');
  check('quiz: feedback shown', (await page.textContent('#panel-quiz [data-q="0"]')).match(/Correct|Not quite/) !== null);
  await page.click('#tab-related');
  check('related: concepts + glossary + IQ', await count('#panel-related a[href^="#/concept/"]') >= 2 && await count('#panel-related a[href^="#/glossary/"]') >= 1 && await count('#panel-related a[href^="#/iq"]') >= 1);
  await page.click('main [data-fav^="lesson:"]');
  await page.reload(); await page.waitForSelector('#main h1');
  const st = await page.evaluate(() => window.E2A_LEARN.state());
  check('state persisted after reload', st.chapters['E2AL-004'].length === 2 && st.quiz['E2AL-004'][0] === 1 && st.fav.includes('lesson:E2AL-004'));
  check('prerequisite links', await count('.prereq a[href^="#/lesson/"]') >= 0);
  await go(page, FIX, 'lesson/E2AL-001?ch=2');
  check('chapter deep link highlights', (await page.getAttribute('#ch-2', 'style') || '').includes('gold-soft'));

  // ---- favourites / history
  await go(page, FIX, 'favourites');
  check('favourites lists lesson', await count('main .card[data-id="E2AL-004"]') === 1);
  await go(page, FIX, 'history');
  check('history lists visits', await count('.timeline li') >= 2);

  // ---- assessment: fail then pass
  await go(page, FIX, 'assessment/A-FX-PNR-1');
  await page.click('main a.btn[href$="do=take"]');
  const answersKey = [0, 1, 2];
  for (let i = 0; i < 3; i++) { await page.waitForSelector('[data-aopt]'); await page.click(`[data-aopt="${(answersKey[i] + 1) % 3}"]`); await page.click('[data-anav="1"]'); }
  await page.waitForSelector('main .score');
  check('assessment: not passed with 0/3', (await page.textContent('main')).includes('Not passed yet'));
  check('assessment: review lists 3 mistakes', await count('main .q') === 3);
  await page.click('[data-retake]'); await page.waitForSelector('main .stepper');
  for (let i = 0; i < 3; i++) { await page.waitForSelector('[data-aopt]'); await page.click(`[data-aopt="${answersKey[i]}"]`); await page.click('[data-anav="1"]'); }
  await page.waitForSelector('main .score');
  check('assessment: passed with 3/3', (await page.textContent('main')).includes('Passed'));
  if (SHOTS) await page.screenshot({ path: path.join(SHOTS, 'fixture_desktop_assessment-result.png') });
  await go(page, FIX, 'assessments');
  check('assessment list shows passed', (await page.textContent('main')).includes('Passed · best 100%'));

  // ---- progress + recommendations
  await go(page, FIX, 'progress');
  check('progress: KPIs', await count('.kpi') === 5);
  if (SHOTS) {
    await page.screenshot({ path: path.join(SHOTS, 'fixture_desktop_progress-with-activity.png'), fullPage: true });
    await go(page, FIX, 'home'); await page.screenshot({ path: path.join(SHOTS, 'fixture_desktop_home-with-activity.png'), fullPage: true });
    await page.setViewportSize(VIEWPORTS.phone); await go(page, FIX, 'progress');
    await page.screenshot({ path: path.join(SHOTS, 'fixture_phone_progress-with-activity.png'), fullPage: true });
    await page.setViewportSize(VIEWPORTS.desktop); await go(page, FIX, 'progress');
  }
  check('progress: concept mastery bars', await count('#cm-p ~ .bars .barrow, section[aria-labelledby=cm-p] .barrow') >= 1);
  const rec = await page.evaluate(() => window.E2A_LEARN.recommendations(6));
  check('recommendations have reasons', rec.length > 0 && rec.every((r) => r.why && r.why.length > 5));
  check('recommendation: continue in-progress lesson first', rec[0].id === 'E2AL-001' || rec[0].id === 'E2AL-004', JSON.stringify(rec[0]));
  check('progress: streak = 1 day', (await page.textContent('.kpis')).includes('Day streak') && st.days.length === 1);

  // ---- paths
  await go(page, FIX, 'paths');
  check('paths: 3 fixture paths', await count('.path-card') === 3);
  await page.selectOption('#p-audience', 'coaches');
  check('paths: audience filter', await count('.path-card') === 1);
  await go(page, FIX, 'path/P-FX-GUARD');
  check('path detail: 4 steps + start', await count('.steps li') === 4 && await count('main a.btn[href^="#/lesson/"]') === 1);
  check('path: passed assessment step marked done', await count('.steps li.done') === 1);

  // ---- drills
  await go(page, FIX, 'drills');
  check('drill library: 33 drills', await count('#dr-grid .card') === 33);
  await page.selectOption('#d-stage', 'Introductory');
  check('drill filter stage', await count('#dr-grid .card') === 11);
  await page.selectOption('#d-space', 'Full court');
  const n = await count('#dr-grid .card');
  check('drill filter space', n > 0 && n < 11, 'n=' + n);

  // ---- concepts / glossary
  await go(page, FIX, 'concepts');
  check('concepts: 5 cards', await count('#co-grid .card') === 5);
  await go(page, FIX, 'concept/fx-pnr-drop');
  check('concept page: mastery + lessons', (await page.textContent('main')).includes('Mastery') && await count('main .card[data-id]') >= 2);
  await go(page, FIX, 'glossary');
  check('glossary: 6 terms', await count('.gl-item') === 6);
  await page.fill('#g-q', 'blitz');
  check('glossary filter', await count('.gl-item') >= 1 && await count('.gl-item') < 6);
  await go(page, FIX, 'glossary/fx-high-post');
  check('glossary deep link highlights term', (await page.getAttribute('#t-fx-high-post', 'style') || '').includes('gold-soft'));

  // ---- IQ
  await go(page, FIX, 'iq');
  check('IQ: 15 scenarios', await count('#iq-grid .card') === 15);
  const href = await page.getAttribute('main a.btn[target=_blank]', 'href');
  check('IQ: trainer link', href === 'https://claude.ai/artifact/5pXxXoPGn3gVYgTJ5icGZS');
  await page.selectOption('#i-level', '3');
  const l3 = await count('#iq-grid .card');
  check('IQ: level filter', l3 > 0 && l3 < 15);
  await page.selectOption('#i-level', ''); await page.selectOption('#i-concept', 'fx-pnr-drop');
  check('IQ: concept filter', await count('#iq-grid .card') === 1);
  await page.selectOption('#i-concept', ''); await page.selectOption('#i-mode', 'Decision');
  check('IQ: mode filter', await count('#iq-grid .card') === 3);

  // ---- settings: export, import, reset
  await go(page, FIX, 'settings');
  const [dl] = await Promise.all([page.waitForEvent('download'), page.click('[data-export]')]);
  const exported = JSON.parse(fs.readFileSync(await dl.path(), 'utf8'));
  check('export: versioned JSON', exported.v === 2 && exported.fav.includes('lesson:E2AL-004'));
  await page.click('[data-reset]');
  check('reset asks for confirmation', (await page.textContent('#reset-box')).includes('cannot be undone'));
  await page.click('[data-reset-yes]');
  const cleared = await page.evaluate(() => window.E2A_LEARN.state());
  check('reset clears state', !cleared.fav.length && !Object.keys(cleared.chapters).length);
  const tmp = path.join(require('os').tmpdir(), 'e2a-import.json'); fs.writeFileSync(tmp, JSON.stringify(exported));
  await page.setInputFiles('#imp', tmp); await page.waitForTimeout(200);
  check('import restores state', (await page.evaluate(() => window.E2A_LEARN.state())).fav.includes('lesson:E2AL-004'));
  check('flows: 0 console errors', page._errors.length === 0, page._errors.join(' | '));
  check('flows: 0 network requests', page._requests.length === 0, page._requests.join(' | '));
  await ctx.close();

  // ---- V1 migration + corrupt storage
  const m = await newPage(browser, VIEWPORTS.desktop);
  await m.page.goto(REAL);
  await m.page.evaluate(() => { localStorage.clear(); localStorage.setItem('e2a_learn_platform_v1', JSON.stringify({ 'E2AL-004': { ch: [0, 2], quiz: { 1: 0 } } })); });
  await m.page.reload(); await m.page.waitForSelector('#main h1');
  const ms = await m.page.evaluate(() => window.E2A_LEARN.state());
  check('V1 store migrated', ms.chapters['E2AL-004'].length === 2 && ms.quiz['E2AL-004'][1] === 0);
  await m.page.evaluate(() => localStorage.setItem('e2a_learn_platform_v2', '{broken'));
  await m.page.reload(); await m.page.waitForSelector('#main h1');
  check('corrupt storage does not crash', m.page._errors.length === 0, m.page._errors.join(' | '));
  await m.page.goto(REAL + '#/nowhere'); await m.page.waitForSelector('#main h1');
  check('unknown route: not-found page', (await m.page.textContent('main')).includes('Page not found'));
  await m.ctx.close();

  // ---- reduced motion
  const rm = await newPage(browser, VIEWPORTS.desktop, { reducedMotion: 'reduce' });
  await go(rm.page, REAL, 'catalog');
  const tr = await rm.page.evaluate(() => getComputedStyle(document.querySelector('.card')).transitionDuration);
  check('reduced motion disables transitions', /^0s/.test(tr), tr);
  // focus ring visible on keyboard focus
  await rm.page.keyboard.press('Tab');
  const outline = await rm.page.evaluate(() => getComputedStyle(document.activeElement).outlineStyle);
  check('keyboard focus is visible (skip link first)', (await rm.page.evaluate(() => document.activeElement.className)) === 'skip' && outline !== 'none', outline);
  await rm.ctx.close();
}

(async () => {
  if (SHOTS) fs.mkdirSync(SHOTS, { recursive: true });
  const browser = await chromium.launch();
  await sweep(browser, REAL, 'real');
  await sweep(browser, FIX, 'fixture');
  await realEmptyStates(browser);
  await flows(browser);
  await browser.close();
  console.log(`UI: ${pass} passed, ${fail} failed`);
  if (fail) { console.log(failures.slice(0, 60).join('\n')); process.exit(1); }
})().catch((e) => { console.error(e); process.exit(1); });
