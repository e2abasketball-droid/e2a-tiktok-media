// E2A learnlab Playbook Player: Playwright end-to-end test + JPEG screenshots (clock stepped by the test, ?clock=manual).
//   python3 -I interactive/learnlab-player/build.py && NODE_PATH=$(npm root -g) node interactive/learnlab-player/tests/test_player.js [--shots DIR]
// Proves: 0 console errors, the play is drawn from the dump (ball holder moves with the frames), play/pause, speed, scrub,
// arrows / graphics / trails toggles change the pixels, player selection (click on the canvas), loop a moment stays inside
// the loop window, sequential branch compare switches branch at the end and restarts before the fork, quiz answers give
// feedback, keyboard step, phone layout without horizontal overflow.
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
  const ctx = await browser.newContext({viewport: {width: 1280, height: 900}});
  const page = await ctx.newPage();
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(HTML + '?clock=manual');
  const P = (fn, ...a) => page.evaluate(([f, args]) => window.__player[f](...args), [fn, a]);
  const st = () => P('state');
  const pix = () => page.evaluate(() => { const c = document.getElementById('court'); return c.toDataURL('image/png').length; });
  const hash = () => page.evaluate(() => { const c = document.getElementById('court'); const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let h = 0; for (let i = 0; i < d.length; i += 97) h = (h * 31 + d[i]) >>> 0; return h; });
  const shot = async (name) => { if (SHOTS) await page.screenshot({path: path.join(SHOTS, name + '.jpg'), type: 'jpeg', quality: 80}); };

  const data = await page.evaluate(() => window.__player.data);
  ok(data.groups.length >= 5, 'groups embedded', `${data.groups.length} groups, refused ${data.refused.length}`);
  // play from the dump: step the clock 0 -> 3 s in 15 steps, the drawing changes
  await P('load', 0, 0);
  const h0 = await hash();
  for (let i = 1; i <= 6; i++) { await P('setTime', i * 0.6); if (i % 2 === 0) await shot(`01_ddrag_a_t${(i * 0.6).toFixed(1)}`); }
  ok((await hash()) !== h0, 'frames advance with the clock');
  // play / pause / speed via step
  await P('setTime', 0); await P('setSpeed', 2); await P('play'); await P('step', 0.5);
  let s = await st();
  ok(s.playing && Math.abs(s.t - 0.5) < 1e-6 && s.speed === 2, 'play + speed state', JSON.stringify({t: s.t, speed: s.speed}));
  await P('pause'); ok(!(await st()).playing, 'pause');
  // scrub via the range input
  await page.fill('#scrub', '500').catch(() => {});
  await page.evaluate(() => { const r = document.getElementById('scrub'); r.value = '500'; r.dispatchEvent(new Event('input')); });
  s = await st(); ok(Math.abs(s.t - data.groups[0].plays[0].duration / 2) < 0.02, 'scrub to 50 %', s.t.toFixed(2));
  // toggles change pixels (at the pass moment: arrows + pass arrow + screens)
  await P('setTime', 3.3);
  const hA = await hash(); await P('toggle', 'arrows', false); await P('toggle', 'graphics', false);
  const hB = await hash(); ok(hA !== hB, 'hide arrows + graphics changes the drawing');
  await shot('02_ddrag_a_clean');
  await P('toggle', 'arrows', true); await P('toggle', 'graphics', true); await P('toggle', 'trails', true);
  ok((await hash()) !== hB, 'trails on'); await shot('03_ddrag_a_arrows_trails');
  await P('toggle', 'trails', false);
  // select a player by clicking the canvas on his position
  const xy = await page.evaluate(() => {
    const c = document.getElementById('court'), r = c.getBoundingClientRect(), v = window.E2ACourt.view(c);
    const pl = window.__player.data.groups[0].plays[0]; const st = window.__player.state();
    const F = pl.frames[Math.round(st.t * window.__player.data.hz)].P.O4;
    return [r.left + v.X(F[0]) * r.width / c.width, r.top + v.Y(F[1]) * r.height / c.height];
  });
  await page.mouse.click(xy[0], xy[1]);
  s = await st(); ok(s.sel === 'O4', 'click selects O4', String(s.sel));
  ok((await page.textContent('#sel')).includes('O4'), 'selected player panel');
  await shot('04_select_O4');
  // loop a moment: stepping 6 s keeps t inside the loop window
  await P('loopMoment', 3);
  for (let i = 0; i < 30; i++) await P('step', 0.2);
  s = await st(); ok(s.loop && s.t >= s.loop[0] - 1e-6 && s.t <= s.loop[1] + 1e-6, 'loop stays in its window', JSON.stringify(s.loop));
  await P('loopOff'); await P('pause');
  // explanation shows a validated claim at its moment
  const pl = data.groups[0].plays[0];
  const m = pl.moments.find((q) => q.says.length);
  if (m) { await P('setTime', m.t + 0.01); ok((await page.textContent('#explain')).includes(m.says[0]), 'explanation = validated claim', m.says[0]); }
  await shot('05_explanation');
  // sequential branch compare: at the end of A -> branch B, restarted 1.5 s before the fork
  await P('select', 'O4'); await P('compare', true); await P('setTime', pl.duration - 0.05); await P('play'); await P('step', 0.2);
  s = await st();
  ok(s.p === 1 && Math.abs(s.t - Math.max(0, data.groups[0].fork - 1.5 + 0.0)) < 0.25, 'compare: branch B after A, from before the fork', JSON.stringify({p: s.p, t: s.t.toFixed(2), fork: data.groups[0].fork}));
  ok((await page.textContent('#banner')).includes('Branch B'), 'compare banner');
  await P('step', 1.6); await shot('06_compare_branch_B');
  await P('pause'); await P('compare', false);
  // quiz on this play: answer the correct option -> feedback
  await P('load', 0, 0);
  const n = await page.$$eval('#quiz .opt', (b) => b.length);
  if (n) {
    const idx = pl.items[0].options.findIndex((o) => o.correct);
    await page.click(`#quiz .opt >> nth=${idx}`);
    ok((await page.textContent('#quiz .fb')).startsWith('Yes'), 'quiz feedback on the correct option');
    await P('setTime', pl.items[0].t); await shot('07_quiz_freeze');
  }
  // other families render, keyboard step
  await P('load', 1, 2); await P('setTime', 3.0); await shot('08_e2al3_r3');
  await page.keyboard.press('ArrowRight'); s = await st(); ok(Math.abs(s.t - (3 + 1 / data.hz)) < 1e-6, 'keyboard step');
  // phone layout
  const phone = await browser.newContext({viewport: {width: 390, height: 844}, isMobile: true, hasTouch: true});
  const pp = await phone.newPage(); pp.on('pageerror', (e) => errors.push(String(e)));
  await pp.goto(HTML + '?clock=manual'); await pp.evaluate(() => window.__player.setTime(3.3));
  const over = await pp.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  ok(over <= 1, 'phone: no horizontal overflow', String(over));
  if (SHOTS) await pp.screenshot({path: path.join(SHOTS, '09_phone.jpg'), type: 'jpeg', quality: 80, fullPage: false});
  ok(errors.length === 0, '0 console errors', errors.join(' | '));
  await browser.close();
  console.log(`${passed} passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
})();
