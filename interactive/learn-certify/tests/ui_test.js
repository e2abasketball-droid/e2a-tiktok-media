// E2A Learn Certify - Playwright end-to-end test (desktop 1280x900 + mobile 390x844 touch).
//   python3 -I interactive/learn-certify/build.py && NODE_PATH=$(npm root -g) node interactive/learn-certify/tests/ui_test.js [shots dir]
const {chromium, devices} = require('playwright');
const path = require('path');
const fs = require('fs');
const os = require('os');
const {execFileSync} = require('child_process');
const ROOT = path.resolve(__dirname, '..', '..', '..');
const HTML = 'file://' + path.resolve(__dirname, '..', 'dist', 'e2a-learn-certify.html');
const SHOTS = process.argv[2] || null;
if (SHOTS) fs.mkdirSync(SHOTS, {recursive: true});
let passed = 0, failed = 0;
const ok = (c, n, x = '') => { if (c) { passed++; console.log('PASS', n); } else { failed++; console.log('FAIL', n, x); } };
const py = (args) => execFileSync('python3', ['-I', ...args], {cwd: ROOT}).toString();
const pyVerify = (rec) => { const f = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'cert-')), 'r.json'); fs.writeFileSync(f, JSON.stringify(rec));
  try { py(['tools/learn_assess/certificate.py', 'verify', '--record', f, '--key-source', 'demo']); return true; } catch (e) { return false; } };

async function answerAllViaUI(page, shot) {
  const n = await page.evaluate(() => window.__certify.S.form.items.length);
  const types = new Set();
  for (let i = 0; i < n; i++) {
    const {id, type, ans} = await page.evaluate(() => { const C = window.__certify; const it = C.S.form.items[C.S.i]; return {id: it.id, type: C.Q[it.id].type, ans: C.correctAnswer(it.id)}; });
    types.add(type);
    for (const a of [].concat(ans)) await page.click(`button[data-opt="${a}"]`);
    if (shot && i === 0) await shot('03_question');
    if (shot && type === 'order') await shot('04_order');
    if (i === n - 1) await page.evaluate(() => { window.__certify.S.t0 -= 20 * 60 * 1000; });
    await page.click('#next');
  }
  return types;
}

async function run(label, ctxOpts) {
  const browser = await chromium.launch();
  const ctx = await browser.newContext(ctxOpts);
  const page = await ctx.newPage();
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  const shot = async (n) => { if (SHOTS) await page.screenshot({path: path.join(SHOTS, `${label}_${n}.jpg`), type: 'jpeg', quality: 78, fullPage: true}); };
  await page.goto(HTML + '?clock=manual&seed=ui-1');
  await page.evaluate(() => localStorage.clear()); await page.reload();
  const W = await page.evaluate(() => [document.scrollingElement.scrollWidth, window.innerWidth]);
  ok(W[0] <= W[1], `${label}: no horizontal overflow on home`, W);
  ok((await page.textContent('main')).includes('Develop your Basketball IQ.'), `${label}: positioning line`);
  ok((await page.$$('button[data-exam]')).length === 3, `${label}: three levels`);
  ok((await page.textContent('footer')).includes('not official titles'), `${label}: disclaimer`);
  await shot('01_home');
  // prerequisite lock
  await page.click('button[data-exam="EXAM-L2"]');
  ok(await page.$eval('#begin', (b) => b.disabled), `${label}: Intermediate locked before Foundation`);
  await page.click('text=Back');
  // Foundation, answered correctly through the UI
  await page.click('button[data-exam="EXAM-L1"]'); await shot('02_intro');
  await page.click('#begin');
  const form = await page.evaluate(() => window.__certify.S.form);
  const pyForm = JSON.parse(py(['tools/learn_assess/exam.py', 'form', 'EXAM-L1', '--seed', 'ui-1']));
  ok(form.form_id === pyForm.form_id && JSON.stringify(form.items) === JSON.stringify(pyForm.items), `${label}: browser form == Python form`);
  const types = await answerAllViaUI(page, shot);
  ok((await page.textContent('#verdict')).includes('PASSED'), `${label}: perfect attempt passes`, await page.textContent('main'));
  ok((await page.textContent('#score')).includes('100.0'), `${label}: 100 %`);
  await shot('05_results');
  await page.fill('#name', 'Alex Example');
  await page.click('#makeCert');
  const svg = await page.innerHTML('.cert');
  ok(svg.includes('DEMO – NOT VALID') && svg.includes('Not an official title'), `${label}: certificate stamped DEMO + disclaimer`);
  ok(svg.includes('data:image/png;base64'), `${label}: logo embedded`);
  await shot('06_certificate');
  const rec = await page.evaluate(() => window.__certify.S.cert);
  ok(pyVerify(rec), `${label}: browser certificate verifies in Python (demo key)`);
  ok(!pyVerify(Object.assign({}, rec, {pct: 99.9})), `${label}: tampered record fails in Python`);
  await page.click('text=Verify it');
  await page.click('#doVerify');
  ok((await page.textContent('#verifyOut')).startsWith('VALID'), `${label}: verify page VALID`);
  await page.fill('#rec', JSON.stringify(Object.assign({}, rec, {name: 'Sam Sample'})));
  await page.click('#doVerify');
  ok((await page.textContent('#verifyOut')) === 'INVALID', `${label}: verify page catches tampering`);
  await shot('07_verify');
  // retake rule: an immediate retake is blocked (24 h)
  await page.goto(HTML + '?clock=manual&seed=ui-2');
  await page.click('button[data-exam="EXAM-L1"]');
  ok(await page.$eval('#begin', (b) => b.disabled), `${label}: retake blocked within 24 h`);
  // failing attempt: no certificate, lessons to review
  await page.goto(HTML + '?clock=manual&seed=ui-3');
  await page.click('#unlock');
  await page.click('button[data-exam="EXAM-L3"]'); await page.click('#begin');
  const prevIds = await page.evaluate(() => window.__certify.store().attempts['EXAM-L1'][0].ids);
  await page.evaluate(() => { const C = window.__certify; for (const it of C.S.form.items) { const q = C.Q[it.id]; C.S.answers[it.id] = q.type === 'multi' ? q.options.filter((o) => !o.correct).map((o) => o.id) : q.type === 'order' ? q.options.slice().sort((a, b) => b.position - a.position).map((o) => o.id) : q.options.find((o) => !o.correct).id; } C.finish(3000); });
  ok((await page.textContent('#verdict')).includes('NOT PASSED'), `${label}: wrong answers fail`);
  ok(!(await page.$('#makeCert')), `${label}: no certificate after a fail`);
  ok((await page.$$('#lessons p')).length > 0, `${label}: lessons to review listed`);
  await shot('08_fail');
  // Advanced via UI: covers multi / order interactions
  await page.goto(HTML + '?clock=manual&seed=ui-4');
  await page.click('button[data-exam="EXAM-L3"]'); await page.click('#begin');
  const prev2 = await page.evaluate(() => window.__certify.store().attempts['EXAM-L3'].slice(-1)[0].ids);
  const ids2 = await page.evaluate(() => window.__certify.S.form.items.map((i) => i.id));
  ok(ids2.filter((x) => prev2.includes(x)).length <= 0.3 * ids2.length, `${label}: retake form overlaps <= 30 % with the previous form`);
  const t2 = await answerAllViaUI(page, null);
  ok(t2.has('multi') || t2.has('order'), `${label}: UI answered multi/order items`, [...t2]);
  ok((await page.textContent('#verdict')).includes('PASSED'), `${label}: Advanced perfect via UI passes`);
  const W2 = await page.evaluate(() => [document.scrollingElement.scrollWidth, window.innerWidth]);
  ok(W2[0] <= W2[1], `${label}: no horizontal overflow on results`, W2);
  ok(errors.length === 0, `${label}: 0 console errors`, errors.join('\n'));
  await browser.close();
  return [...types, ...t2];
}

(async () => {
  const t1 = await run('desktop', {viewport: {width: 1280, height: 900}});
  const t2 = await run('mobile', {...devices['iPhone 13'], viewport: {width: 390, height: 844}});
  console.log('item types answered through the UI:', [...new Set([...t1, ...t2])].sort().join(', '));
  console.log(`UI TEST: ${passed} passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
