// E2A learnlab 7.2: Playwright end-to-end test of the assessment + certificate prototype (+ JPEG screenshots).
//   python3 -I interactive/learnlab-cert/build.py && NODE_PATH=$(npm root -g) node interactive/learnlab-cert/tests/test_cert.js [--shots DIR]
// Proves: 0 console errors; SHA-256 / HMAC known-answer vectors; prerequisites lock; content -> quiz -> score ->
// explanations -> certificate; the browser's DEMO code VERIFIES with the Python reference (certify.py verify) and a tampered
// record does NOT; different seeds give different draws / option orders; TOO_FAST and SAME_KEY_PATTERN block the
// certificate; failing score gives no certificate; the 24 h retake rule blocks an immediate retake.
const {chromium} = require('playwright');
const path = require('path');
const fs = require('fs');
const os = require('os');
const {execFileSync} = require('child_process');
const HTML = 'file://' + path.resolve(__dirname, '..', 'dist', 'e2a-iq-certificates.html');
const REPO = path.resolve(__dirname, '..', '..', '..');
const si = process.argv.indexOf('--shots');
const SHOTS = si > 0 ? process.argv[si + 1] : null;
if (SHOTS) fs.mkdirSync(SHOTS, {recursive: true});
let passed = 0, failed = 0;
const ok = (c, n, x = '') => { if (c) { passed++; console.log('PASS ', n, x); } else { failed++; console.log('FAIL ', n, x); } };
const pyVerify = (rec) => {
  const f = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'e2a-cert-')), 'record.json');
  fs.writeFileSync(f, JSON.stringify(rec));
  try { execFileSync('python3', ['-I', path.join(REPO, 'tools', 'lab', 'learnlab', 'certify.py'), 'verify', '--record', f], {env: {...process.env, E2A_CERT_SECRET: ''}, stdio: 'pipe'}); return true; } catch (e) { return false; }
};

(async () => {
  const browser = await chromium.launch();
  const page = await (await browser.newContext({viewport: {width: 1100, height: 900}})).newPage();
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(HTML + '?clock=manual');
  await page.evaluate(() => localStorage.clear()); await page.reload();
  const C = (fn, ...a) => page.evaluate(([f, args]) => window.__cert[f](...args), [fn, a]);
  const shot = async (n, full) => { if (SHOTS) await page.screenshot({path: path.join(SHOTS, n + '.jpg'), type: 'jpeg', quality: 80, fullPage: !!full}); };

  ok((await C('sha256', 'abc')) === 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad', 'sha256 known vector');
  ok((await C('hmacHex', 'key', 'The quick brown fox jumps over the lazy dog')) === 'f7bc83f430538424b13298e6aa6fb143ef4d59a14946175997479dbc2d1a3cd8', 'hmac-sha256 known vector');
  await shot('01_home');
  ok(await page.$eval('button[data-level=intermediate]', (b) => b.disabled), 'intermediate locked before foundation');
  // content -> quiz through the UI
  await page.click('button[data-level=foundation]');
  ok((await page.textContent('#app')).includes('what it covers'), 'content screen'); await shot('02_content');
  await page.click('#startQuiz');
  const st = await C('state');
  ok(st.view === 'quiz' && st.form.items.length === 8, 'quiz form of 8', st.form.form_id);
  await shot('03_question');
  // answer every question correctly through the UI
  const data = await page.evaluate(() => window.__cert.data);
  for (let i = 0; i < st.form.items.length; i++) {
    const s = await C('state');
    const right = await page.evaluate((id) => { const p = window.__cert.data.pool.find((q) => q.id === id); return p.options.find((o) => o.correct).label; }, s.form.items[i]);
    const btns = await page.$$('.opt');
    for (const b of btns) { if ((await b.textContent()).slice(3) === right) { await b.click(); break; } }
    if (i < st.form.items.length - 1) await page.click('#next');
  }
  // finish with a realistic time (the UI timer would read ~0 s in a test: TOO_FAST is tested separately)
  await C('finish', 8 * 20);
  let r = (await C('state')).result;
  ok(r.passed && r.pct === 100, 'score 100 % PASS', JSON.stringify(r));
  await shot('04_results', true);
  await page.click('#toCert'); await page.fill('#name', 'Alex  Example'); await page.click('#mkCert');
  const rec = (await C('state')).rec;
  ok(rec && rec.name === 'Alex Example' && rec.demo && /^[A-Z2-7]{4}-[A-Z2-7]{4}-[A-Z2-7]{4}$/.test(rec.code), 'certificate record', rec && rec.code);
  ok(rec.disclaimer.includes('Not an official'), 'disclaimer on the certificate');
  await page.waitForTimeout(300); await shot('05_certificate', true);
  ok(pyVerify(rec), 'browser DEMO code verifies with certify.py (same canonical record + HMAC)');
  ok(!pyVerify({...rec, pct: 80.0}), 'tampered score fails verification');
  ok(!pyVerify({...rec, name: 'Someone Else'}), 'tampered name fails verification');
  const png = await page.$eval('#dl', (a) => a.href.length);
  ok(png > 50000, 'PNG download link', `${png} chars`);
  // anti-guessing + randomisation
  const f1 = await C('makeForm', 'intermediate', 'seed-1', []), f2 = await C('makeForm', 'intermediate', 'seed-2', []);
  ok(f1.form_id !== f2.form_id && JSON.stringify(f1.items.map((i) => i.options.map((o) => o.act))) !== JSON.stringify(f2.items.map((i) => i.options.map((o) => o.act))), 'different seeds -> different draw / option order');
  const f3 = await C('makeForm', 'intermediate', 'seed-3', f1.items.map((i) => i.id));
  const overlap = f3.items.filter((i) => f1.items.some((j) => j.id === i.id)).length;
  ok(overlap <= 5, 'retake form overlap <= 50 %', `${overlap}/10`);
  const allRight = Object.fromEntries(f1.items.map((i) => [i.id, i.options.find((o) => o.correct).key]));
  ok((await C('grade', f1, allRight, 10)).flags.includes('TOO_FAST'), 'TOO_FAST blocks the certificate');
  const allA = Object.fromEntries(f1.items.map((i) => [i.id, 'A']));
  const gA = await C('grade', f1, allA, 300); ok(!gA.passed && gA.flags.includes('SAME_KEY_PATTERN'), 'same-letter pattern flagged');
  const wrong = Object.fromEntries(f1.items.map((i) => [i.id, i.options.find((o) => !o.correct).key]));
  ok(!(await C('grade', f1, wrong, 300)).passed, 'wrong answers -> no pass');
  // retake rule: the foundation attempt just happened
  const rt = await page.evaluate(() => window.__cert.canRetake('foundation', new Date()));
  ok(rt[0] === false && rt[1].includes('24'), 'retake blocked for 24 h', rt[1]);
  // phone
  const ph = await (await browser.newContext({viewport: {width: 390, height: 844}, isMobile: true})).newPage();
  ph.on('pageerror', (e) => errors.push(String(e)));
  await ph.goto(HTML + '?clock=manual');
  await ph.evaluate(() => { window.__cert.setSkip(true); window.__cert.startQuiz('advanced', 'phone'); });
  ok((await ph.evaluate(() => document.documentElement.scrollWidth - innerWidth)) <= 1, 'phone: no horizontal overflow');
  if (SHOTS) await ph.screenshot({path: path.join(SHOTS, '06_phone_question.jpg'), type: 'jpeg', quality: 80});
  ok(errors.length === 0, '0 console errors', errors.join(' | '));
  await browser.close();
  console.log(`${passed} passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
})();
