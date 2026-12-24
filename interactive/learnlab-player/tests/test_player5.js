// E2A learnlab Playbook Player, learn5 (S2 wave 5) features: Playwright end-to-end test + JPEG screenshots.
//   python3 -I interactive/learnlab-player/build.py && NODE_PATH=$(npm root -g) node interactive/learnlab-player/tests/test_player5.js [--shots DIR]
// Proves: 0 console errors; the new lab plays are selectable; BRANCH VIEW (pnr coverage family + owner sentence): the clip
// stops at the shared fork and asks for a coverage, choosing one plays that branch from just before the fork and shows its
// outcome; the branches are pixel-identical before the fork; WRONG/RIGHT toggle (Last Man pair): keeps the clock, swaps the
// clip, identical frame before the fork, different after (with the ghost of the other clip's X3); keyboard W toggles;
// phone layout without horizontal overflow. deviceScaleFactor 1.
const {chromium} = require('playwright');
const path = require('path');
const fs = require('fs');
const HTML = 'file://' + path.resolve(__dirname, '..', 'dist', 'e2a-playbook-player.html');
const si = process.argv.indexOf('--shots');
const SHOTS = si > 0 ? process.argv[si + 1] : null;
if (SHOTS) fs.mkdirSync(SHOTS, {recursive: true});
let passed = 0, failed = 0;
const ok = (c, n, x = '') => { if (c) { passed++; console.log('PASS ', n, x); } else { failed++; console.log('FAIL ', n, x); } };

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({viewport: {width: 1280, height: 900}, deviceScaleFactor: 1});
  const page = await ctx.newPage();
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(HTML + '?clock=manual');
  const P = (fn, ...a) => page.evaluate(([f, args]) => window.__player[f](...args), [fn, a]);
  const st = () => P('state');
  const hash = () => page.evaluate(() => { const c = document.getElementById('court'); const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let h = 0; for (let i = 0; i < d.length; i += 53) h = (h * 31 + d[i]) >>> 0; return h; });
  const shot = async (name) => { if (SHOTS) await page.screenshot({path: path.join(SHOTS, name + '.jpg'), type: 'jpeg', quality: 82}); };
  const groups = await page.evaluate(() => window.__player.data.groups.map((g, i) => ({i, name: g.name, view: g.view || 'family', n: g.plays.length, fork: g.fork, ids: g.plays.map((p) => p.id)})));
  const gi = (pred) => groups.find(pred);

  // ---------------------------------------------------------------- branch view: pnr coverage family
  const pnr = gi((g) => g.view === 'branch' && g.ids.some((x) => x.startsWith('lab-s2-pnr-drop')));
  ok(pnr && pnr.n >= 5, 'pnr branch family embedded', pnr && `${pnr.n} branches, fork ${pnr.fork}`);
  await page.selectOption('#group', String(pnr.i));
  let s = await st();
  ok(s.view === 'branch' && !s.chosen, 'branch view starts with the choice pending');
  const leak = await page.evaluate(() => (document.getElementById('meta').textContent + ' ' + document.getElementById('explain').textContent + ' ' + document.getElementById('banner').textContent).toLowerCase());
  ok(!/\b(drop|blitz|hedge|ice)\b/.test(leak) && (await page.$eval('#quizCard', (e) => e.style.display)) === 'none', 'nothing names the branch before the choice', leak.slice(0, 80));
  // same start: every branch draws the same picture before the fork
  const pre = [];
  for (let b = 0; b < pnr.n; b++) { await page.evaluate((b) => { window.__player.load(window.__player.state().g, b); window.__player.setTime(1.0); }, b); pre.push(await hash()); }
  ok(new Set(pre).size === 1, 'all branches identical before the fork (t = 1.0 s)', `${pre.length} branches`);
  await P('load', pnr.i, 0);
  await P('play');
  for (let k = 0; k < 40 && (await st()).playing; k++) await P('step', 0.1);
  s = await st();
  ok(!s.playing && Math.abs(s.t - pnr.fork) < 1e-6, 'clip stops at the fork and asks', `t=${s.t.toFixed(2)}`);
  const pulse = await page.evaluate(() => !!document.querySelector('#choose .pick.pulse'));
  const bannerTxt = await page.textContent('#banner');
  ok(pulse && /Decision/.test(bannerTxt), 'choice highlighted + banner asks', bannerTxt);
  await shot('01_pnr_branch_decision');
  const labels = await page.$$eval('#choose .pick button', (bs) => bs.map((b) => b.textContent));
  ok(labels.includes('Drop') && labels.includes('Switch') && labels.includes('Blitz'), 'coverage buttons', labels.join(', '));
  await page.click('#choose .pick button:has-text("Blitz")');
  s = await st();
  ok(s.chosen && /blitz/.test(s.play) && s.playing && s.t < pnr.fork, 'choosing Blitz plays that branch from before the fork', `${s.play} t=${s.t.toFixed(2)}`);
  await P('pause'); await P('setTime', 4.2);
  const out = await page.textContent('#outcome');
  ok(/Kick-out/.test(out) && /O3 shoots/.test(out), 'outcome of the chosen branch shown', out.slice(0, 90));
  await shot('02_pnr_blitz_outcome');
  const hBlitz = await hash();
  await page.click('#choose .pick button:has-text("Switch")'); await P('pause'); await P('setTime', 4.2);
  ok((await hash()) !== hBlitz && /Post-finish/.test(await page.textContent('#outcome')), 'another coverage = another outcome');

  // ---------------------------------------------------------------- owner sentence branches
  const own = gi((g) => g.view === 'branch' && g.ids.some((x) => x.startsWith('lab-s2-wing-pnr')));
  ok(own && own.n === 2, 'owner-sentence branch view embedded', own && own.ids.join(' | '));
  await page.selectOption('#group', String(own.i));
  await P('play'); for (let k = 0; k < 60 && (await st()).playing; k++) await P('step', 0.1);
  s = await st();
  ok(Math.abs(s.t - own.fork) < 1e-6 && !s.chosen, 'owner sentence stops at its fork', `fork ${own.fork}`);
  await page.click('#choose .pick button:has-text("Switch")'); await P('pause'); await P('setTime', 8.0);
  ok(/Post-finish/.test(await page.textContent('#outcome')), 'owner sentence switch outcome');
  await shot('03_owner_sentence_switch');

  // ---------------------------------------------------------------- Last Man wrong / right toggle
  const lm = gi((g) => g.view === 'wrongright');
  ok(lm && Math.abs(lm.fork - 2.429) < 1e-6, 'Last Man pair with the authored fork', lm && lm.fork);
  await page.selectOption('#group', String(lm.i));
  await P('setTime', 2.0);
  const hw = await hash(); await P('setWR', 'right'); const hr = await hash();
  s = await st();
  ok(hw === hr && s.wr === 'right' && Math.abs(s.t - 2.0) < 1e-6, 'toggle keeps the clock; identical before the fork');
  await P('setTime', 3.6);
  const r36 = await hash(); await page.click('#btnWrong'); s = await st();
  ok((await hash()) !== r36 && s.wr === 'wrong' && Math.abs(s.t - 3.6) < 1e-6, 'after the fork the toggle changes the picture');
  const cls = await page.getAttribute('#banner', 'class');
  ok(cls === 'wrong' && /WRONG/.test(await page.textContent('#banner')), 'wrong clip labelled (defence error = red)');
  await shot('04_lastman_wrong_ghost');
  await page.keyboard.press('w'); s = await st();
  ok(s.wr === 'right', 'keyboard W toggles');
  await shot('05_lastman_right');

  // ---------------------------------------------------------------- single new plays + quiz items attached
  const flare = gi((g) => g.ids[0] === 'lab-s2-flare-v33c');
  await page.selectOption('#group', String(flare.i));
  const qn = await page.$$eval('#quiz .opt', (b) => b.length);
  ok(qn >= 3, 'new L5 quiz items attached to the new plays', `${qn} options`);
  // phone layout
  await page.setViewportSize({width: 390, height: 844});
  await page.selectOption('#group', String(pnr.i));
  const ov = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  if (ov > 0) console.log('wide:', await page.evaluate(() => [...document.querySelectorAll('body *')].filter((e) => e.getBoundingClientRect().right > window.innerWidth + 0.5).map((e) => e.tagName + '#' + e.id + '.' + e.className).slice(0, 8).join(' ')));
  ok(ov <= 0, 'phone: no horizontal overflow', ov);
  ok(errors.length === 0, '0 console errors', errors.join(' | '));
  await browser.close();
  console.log(`${passed} passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
})();
