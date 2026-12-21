// Playwright smoke test of the V005 gallery: desktop 1280x900 + phone 390x844.
// Checks: no horizontal overflow, 0 console errors / page errors, every section present and non-empty,
// every card carries a status label and a "Reviewed by" line, no broken images.
// Usage: NODE_PATH=$(npm root -g) node interactive/learn-gallery/tests/smoke_test.js <gallery.html> [shotsDir]
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const SECTIONS = ['summary', 'lessons', 'fixes', 'structure', 'interactive', 'certifications', 'platform',
  'launch', 'learning', 'quality', 'decisions'];
const STATUSES = ['VALIDATED_AUTO', 'PENDING_HUMAN_REVIEW', 'READY_FOR_REVIEW', 'PRODUCTION_CANDIDATE',
  'FUNCTIONAL_PROTOTYPE', 'EXPERIMENT', 'BLOCKED'];

(async () => {
  const file = path.resolve(process.argv[2] || path.join(__dirname, '..', 'dist', 'e2a-learn-v005-gallery.html'));
  const shots = process.argv[3];
  if (shots) fs.mkdirSync(shots, { recursive: true });
  const browser = await chromium.launch();
  let fails = 0;
  const check = (ok, msg) => { console.log(`${ok ? 'PASS' : 'FAIL'} ${msg}`); if (!ok) fails++; };
  for (const vp of [{ name: 'desktop', width: 1280, height: 900 }, { name: 'mobile', width: 390, height: 844 }]) {
    const ctx = await browser.newContext({ viewport: { width: vp.width, height: vp.height },
      deviceScaleFactor: 1, isMobile: vp.name === 'mobile', hasTouch: vp.name === 'mobile' });
    const page = await ctx.newPage();
    const errors = [];
    page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
    page.on('pageerror', e => errors.push(String(e)));
    await page.goto('file://' + file, { waitUntil: 'load' });
    // force lazy images to load
    await page.evaluate(async () => {
      document.querySelectorAll('img[loading=lazy]').forEach(i => { i.loading = 'eager'; });
      await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; })));
    });
    const r = await page.evaluate(({ SECTIONS, STATUSES }) => {
      const de = document.documentElement;
      const secs = SECTIONS.map(id => { const s = document.getElementById(id);
        return { id, ok: !!s && s.querySelectorAll('.card, .dec, table').length > 0 }; });
      const cards = [...document.querySelectorAll('.card')];
      const noStatus = cards.filter(c => !STATUSES.some(s => c.querySelector('.status-row')?.textContent.includes(s))).length;
      const noRev = cards.filter(c => !/Reviewed by:/.test(c.querySelector('.rev')?.textContent || '')).length;
      const broken = [...document.images].filter(i => !i.closest('#lb') && !i.naturalWidth).length;
      const wide = [...document.querySelectorAll('body *')].filter(el => {
        const b = el.getBoundingClientRect(); return b.right > de.clientWidth + 1 && !el.closest('.tw, .svgwrap, nav.toc, #lb');
      }).slice(0, 5).map(el => el.tagName + '.' + el.className);
      return { sw: de.scrollWidth, cw: de.clientWidth, secs, cards: cards.length, noStatus, noRev, broken,
        imgs: document.images.length, wide, videos: document.querySelectorAll('video').length };
    }, { SECTIONS, STATUSES });
    check(r.sw <= r.cw, `${vp.name}: no horizontal overflow (scrollWidth ${r.sw} <= ${r.cw})${r.wide.length ? ' ' + r.wide.join(',') : ''}`);
    check(errors.length === 0, `${vp.name}: 0 console/page errors${errors.length ? ': ' + errors.slice(0, 3).join(' | ') : ''}`);
    for (const s of r.secs) check(s.ok, `${vp.name}: section #${s.id} present with content`);
    check(r.cards > 40 && r.noStatus === 0, `${vp.name}: ${r.cards} cards, all with a status label (${r.noStatus} missing)`);
    check(r.noRev === 0, `${vp.name}: every card has "Reviewed by" (${r.noRev} missing)`);
    check(r.broken === 0, `${vp.name}: ${r.imgs} images, ${r.broken} broken`);
    check(r.videos === 0, `${vp.name}: no embedded video`);
    if (shots) {
      await page.screenshot({ path: path.join(shots, `${vp.name}-top.png`) });
      for (const id of ['lessons', 'structure', 'certifications', 'decisions']) {
        await page.locator('#' + id).scrollIntoViewIfNeeded();
        await page.evaluate(id => document.getElementById(id).scrollIntoView(), id);
        await page.screenshot({ path: path.join(shots, `${vp.name}-${id}.png`) });
      }
    }
    await ctx.close();
  }
  await browser.close();
  console.log(fails ? `FAILED (${fails})` : 'ALL PASS');
  process.exit(fails ? 1 : 0);
})();
