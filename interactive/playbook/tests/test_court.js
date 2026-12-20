// E2A Interactive Court — Playwright end-to-end test (desktop / tablet / phone).
// Ported to the Innovation Lab (interactive/playbook) from the Learn thread's interactive/court/tests/test_court.js (yavgx0, 781471ce): only paths/labels changed.
//   python3 interactive/playbook/build.py && NODE_PATH=$(npm root -g) node interactive/playbook/tests/test_court.js [--shots DIR]
// Proves: 0 console errors, drag (move a defender), draw (cut, dribble, pass, screen, shoot), branch + compare, undo/redo,
// play/pause, localStorage, touch drawing, responsive layout, and EXPORT -> tools/playbook compiler -> engine validator PASS
// (template/scripts/test-play.mts) for both drawn branches, plus export -> import -> export identity.
const {chromium} = require('playwright');
const fs = require('fs');
const os = require('os');
const path = require('path');
const {execFileSync} = require('child_process');

const HERE = __dirname;
const REPO = path.resolve(HERE, '..', '..', '..');
const HTML = 'file://' + path.resolve(HERE, '..', 'dist', 'e2a-playbook-board.html');
const shotsIdx = process.argv.indexOf('--shots');
const SHOTS = shotsIdx > 0 ? process.argv[shotsIdx + 1] : null;
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'e2a-court-'));
let passed = 0, failed = 0;
const ok = (cond, name, extra = '') => { if (cond) { passed++; console.log('PASS ', name, extra); } else { failed++; console.log('FAIL ', name, extra); } };

async function newPage(browser, opts) {
  const ctx = await browser.newContext({acceptDownloads: true, ...opts});
  const page = await ctx.newPage();
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(HTML);
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  await page.waitForSelector('#court .pl');
  return {ctx, page, errors};
}
const scr = (page, x, y, which) => page.evaluate(([x, y, w]) => window.court.toScreen(x, y, w), [x, y, which]);
async function drag(page, from, to, via = []) {
  const a = await scr(page, ...from);
  await page.mouse.move(a[0], a[1]);
  await page.mouse.down();
  for (const p of [...via, to]) {
    const q = await scr(page, ...p);
    await page.mouse.move(q[0], q[1], {steps: 8});
  }
  await page.mouse.up();
}
async function tap(page, p) { const a = await scr(page, ...p); await page.mouse.click(a[0], a[1]); }
const tool = (page, name) => page.click(`.tools button[data-tool="${name}"]`);
const step = (page, k) => page.click(`#steps button[data-step="${k}"]`);
async function shot(page, name) { if (SHOTS) { fs.mkdirSync(SHOTS, {recursive: true}); await page.screenshot({path: path.join(SHOTS, name), fullPage: true}); } }

function validate(pbFile) {
  const py = (args) => execFileSync('python3', args, {cwd: REPO, encoding: 'utf8'});
  const schemaOut = py(['tools/playbook/schema.py', pbFile]);
  const outDir = path.join(TMP, 'compiled');
  const compOut = py(['tools/playbook/compiler.py', pbFile, '--out-dir', outDir, '--props']);
  const plays = compOut.split('\n').filter((l) => l.startsWith('wrote ') && !l.endsWith('.props.json')).map((l) => l.slice(6).trim());
  let engine = '', code = 0;
  try { engine = execFileSync('node', ['--experimental-strip-types', 'scripts/test-play.mts', ...plays], {cwd: path.join(REPO, 'template'), encoding: 'utf8'}); }
  catch (e) { engine = (e.stdout || '') + (e.stderr || ''); code = e.status || 1; }
  return {schemaOut, plays, engine, code};
}

(async () => {
  const browser = await chromium.launch();

  // ---------------------------------------------------------------- desktop: draw, branch, export -> compile -> validate
  {
    const {ctx, page, errors} = await newPage(browser, {viewport: {width: 1366, height: 900}});
    await page.fill('#playName', 'Drive and kick test'); await page.press('#playName', 'Tab');
    // step 1 -> 2: O3 screens down, X3 follows (defensive edit with the Cut tool), O1 passes to O2
    await tool(page, 'screen'); await drag(page, [-5.2, 6.0], [-4.0, 3.0], [[-4.7, 4.6]]);
    await tool(page, 'cut'); await drag(page, [-4.29, 5.22], [-3.4, 3.6]);
    await tool(page, 'pass'); await drag(page, [0, 8.6], [5.2, 6.0]);
    let st = await page.evaluate(() => window.court.state());
    ok(st.doc.branches[0].steps.length === 2, 'drawing an arrow creates the next step', `${st.doc.branches[0].steps.length} steps`);
    ok(st.doc.branches[0].steps[0].moves.O3 && st.doc.branches[0].steps[0].moves.O3.type === 'screen', 'screen drawn');
    ok(st.doc.branches[0].steps[0].moves.X3 && st.doc.branches[0].steps[0].moves.X3.type === 'defend', 'defender move drawn (defend)');
    ok(st.doc.branches[0].steps[0].pass && st.doc.branches[0].steps[0].pass.to === 'O2', 'pass drawn O1 -> O2');
    // step 2 -> 3: O2 drives (dribble), X2 follows, X4 helps, O1 cuts to the slot, O2 kicks to O4
    await step(page, 1);
    await tool(page, 'dribble'); await drag(page, [5.2, 6.0], [4.2, 3.6], [[4.9, 4.8]]);
    await tool(page, 'cut'); await drag(page, [4.29, 5.22], [3.4, 3.9]);
    await drag(page, [5.6, 1.1], [3.6, 2.6]);
    await drag(page, [0, 8.6], [-1.5, 9.5]);
    await tool(page, 'pass'); await drag(page, [5.2, 6.0], [6.8, 1.0]);   // from O2's spot at step 2 to O4
    await shot(page, 'court-desktop-drawing.png');
    // step 3: O4 shoots
    await step(page, 2);
    await tool(page, 'shoot'); await tap(page, [6.8, 1.0]);
    st = await page.evaluate(() => window.court.state());
    const A = st.doc.branches[0];
    ok(A.steps.length === 3 && A.steps[2].shot, 'shot at step 3', `${A.steps.length} steps`);
    ok(A.steps[1].moves.O2.type === 'dribble' && A.steps[1].pass.to === 'O4', 'dribble + kick-out pass drawn');
    // drag (Move tool): nudge X1 at step 1 and check the spot holds in later steps
    await step(page, 0); await tool(page, 'move'); await drag(page, [0, 7.4], [0.3, 7.1]);
    st = await page.evaluate(() => window.court.state());
    const x1 = st.doc.branches[0].steps.map((s) => s.pos.X1);
    ok(Math.abs(x1[0][0] - 0.3) < 0.15 && JSON.stringify(x1[0]) === JSON.stringify(x1[2]), 'drag a defender: spot moves and holds in later steps', JSON.stringify(x1[0]));
    // undo / redo
    await page.click('#btnUndo');
    let x1u = (await page.evaluate(() => window.court.state())).doc.branches[0].steps[0].pos.X1;
    ok(Math.abs(x1u[0] - 0) < 1e-6, 'undo restores the defender', JSON.stringify(x1u));
    await page.click('#btnRedo');
    x1u = (await page.evaluate(() => window.court.state())).doc.branches[0].steps[0].pos.X1;
    ok(Math.abs(x1u[0] - 0.3) < 0.15, 'redo re-applies it', JSON.stringify(x1u));
    // spacing analysis
    const score = await page.textContent('#score');
    const rows = await page.$$eval('#spacing > span', (s) => s.length);
    ok(/^\d+$/.test(score) && rows === 15, 'spacing score + 5 nearest-defender rows', `score ${score}`);
    // play / pause / speed
    await page.selectOption('#speed', '2');
    await page.click('#btnPlay'); await page.waitForTimeout(700);
    const tPlay = (await page.evaluate(() => window.court.state())).t;
    await page.click('#btnPlay');
    const t1 = (await page.evaluate(() => window.court.state())).t; await page.waitForTimeout(300);
    const t2 = (await page.evaluate(() => window.court.state())).t;
    ok(tPlay > 0.5 && Math.abs(t2 - t1) < 1e-9, 'play advances time, pause stops it', `t=${tPlay.toFixed(2)}`);
    await shot(page, 'court-desktop-playback.png');
    // branch B from step 2: X4 stays home, O2 drives to the rim and lays it up
    await step(page, 1);
    await page.click('#btnBranch');
    await tool(page, 'dribble'); await drag(page, [5.2, 6.0], [0.9, 2.2], [[3.8, 3.2]]);
    await tool(page, 'cut'); await drag(page, [4.29, 5.22], [1.9, 3.0]);
    await step(page, 2); await tool(page, 'shoot'); await tap(page, [0.9, 2.2]);
    await page.fill('#readCue', 'X4 stays home'); await page.press('#readCue', 'Tab');
    await page.fill('#readAnswer', 'Drive to the rim'); await page.press('#readAnswer', 'Tab');
    st = await page.evaluate(() => window.court.state());
    ok(st.doc.branches.length === 2 && st.compare && await page.isVisible('#courtCmp'), 'branch B created, side-by-side compare visible');
    ok(JSON.stringify(st.doc.branches[1].steps[0]) === JSON.stringify(st.doc.branches[0].steps[0]), 'branch B shares step 1 with A');
    await page.click('#btnPlay'); await page.waitForTimeout(900);
    await shot(page, 'court-desktop-compare.png');
    await page.click('#btnPlay');
    // export (real download) -> schema -> compile -> engine validator
    const [dl] = await Promise.all([page.waitForEvent('download'), page.click('#btnExport')]);
    const pbFile = path.join(TMP, dl.suggestedFilename());
    await dl.saveAs(pbFile);
    const pb = JSON.parse(fs.readFileSync(pbFile, 'utf8'));
    ok(pb.schema === 'e2a.playbook/v1' && pb.branches.length === 2 && /REVIEW_REQUIRED/.test(pb.status), 'export is e2a.playbook/v1 with 2 branches', dl.suggestedFilename());
    const v = validate(pbFile);
    ok(/^VALID/.test(v.schemaOut), 'exported playbook passes tools/playbook/schema.py', v.schemaOut.trim().split('\n')[0]);
    ok(v.plays.length === 2, 'compiler wrote 2 engine plays', v.plays.map((p) => path.basename(p)).join(', '));
    ok(v.code === 0 && !/FAIL/.test(v.engine), 'engine validator test-play.mts PASS on both compiled branches', (v.engine.trim().split('\n').pop() || '') + (v.code ? '\n' + v.engine.split('\n').filter((l) => l.startsWith('FAIL')).join('\n') : ''));
    fs.writeFileSync(path.join(TMP, 'engine-report.txt'), v.engine);
    if (SHOTS) { fs.copyFileSync(pbFile, path.join(SHOTS, 'court-export.playbook.json')); fs.writeFileSync(path.join(SHOTS, 'court-export-validator.txt'), v.schemaOut + '\n' + v.engine); }
    // export -> import -> export identity (fresh page through the file input)
    const {ctx: ctx2, page: p2, errors: e2} = await newPage(browser, {viewport: {width: 1366, height: 900}});
    await p2.setInputFiles('#fileImport', pbFile);
    await p2.waitForFunction(() => /Imported/.test(document.querySelector('#status').textContent));
    const pb2 = await p2.evaluate(() => window.court.exportDoc());
    ok(JSON.stringify(pb2.branches) === JSON.stringify(pb.branches), 'export -> import -> export is identical');
    // library example loads (flattened engine play) and plays
    await p2.selectOption('#example', '0');
    const exSt = await p2.evaluate(() => window.court.state());
    ok(exSt.doc.branches.length >= 2 && exSt.doc.branches[0].steps.length >= 3, 'library play (Lab example) loads as editable steps', `${exSt.doc.branches[0].steps.length} steps`);
    await shot(p2, 'court-desktop-library-zoom.png');
    // localStorage: reload keeps the drawn play
    await page.reload(); await page.waitForSelector('#court .pl');
    const st3 = await page.evaluate(() => window.court.state());
    ok(st3.doc.branches.length === 2 && st3.doc.name === 'Drive and kick test', 'localStorage keeps the play after reload');
    ok(errors.length === 0 && e2.length === 0, 'desktop: 0 console errors', [...errors, ...e2].join(' | '));
    await ctx.close(); await ctx2.close();
  }

  // ---------------------------------------------------------------- tablet: touch drawing
  {
    const {ctx, page, errors} = await newPage(browser, {viewport: {width: 820, height: 1180}, hasTouch: true, isMobile: true, deviceScaleFactor: 2});
    const cdp = await ctx.newCDPSession(page);
    const touch = async (pts) => {
      const s = [];
      for (const p of pts) s.push(await scr(page, ...p));
      await cdp.send('Input.dispatchTouchEvent', {type: 'touchStart', touchPoints: [{x: s[0][0], y: s[0][1]}]});
      for (const q of s.slice(1)) await cdp.send('Input.dispatchTouchEvent', {type: 'touchMove', touchPoints: [{x: q[0], y: q[1]}]});
      await cdp.send('Input.dispatchTouchEvent', {type: 'touchEnd', touchPoints: []});
    };
    await page.tap('.tools button[data-tool="cut"]');
    await touch([[5.2, 6.0], [5.4, 7.0], [5.6, 8.0], [5.6, 9.0]]);
    const st = await page.evaluate(() => window.court.state());
    const m = st.doc.branches[0].steps[0].moves.O2;
    ok(st.doc.branches[0].steps.length === 2 && m && m.type === 'cut', 'tablet: touch drag draws a cut', JSON.stringify(st.doc.branches[0].steps[1].pos.O2));
    await page.tap('.tools button[data-tool="move"]');
    await touch([[-4.29, 5.22], [-4.6, 5.6], [-4.8, 6.0]]);
    const x3 = (await page.evaluate(() => window.court.state())).doc.branches[0].steps[0].pos.X3;
    ok(Math.abs(x3[0] + 4.8) < 0.2, 'tablet: touch drag moves a defender', JSON.stringify(x3));
    const noScroll = await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1);
    ok(noScroll, 'tablet: no horizontal overflow');
    await shot(page, 'court-tablet.png');
    ok(errors.length === 0, 'tablet: 0 console errors', errors.join(' | '));
    await ctx.close();
  }

  // ---------------------------------------------------------------- phone: responsive + play
  {
    const {ctx, page, errors} = await newPage(browser, {viewport: {width: 390, height: 844}, hasTouch: true, isMobile: true, deviceScaleFactor: 3});
    const box = await page.$eval('#court', (e) => { const r = e.getBoundingClientRect(); return {w: r.width, h: r.height}; });
    ok(box.w >= 340 && box.w <= 392, 'phone: court fills the width', `${box.w.toFixed(0)}x${box.h.toFixed(0)}`);
    const noScroll = await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1);
    ok(noScroll, 'phone: no horizontal overflow');
    await page.selectOption('#example', '0');   // Lab build has one example (Learn build: '1')
    await page.tap('#btnPlay'); await page.waitForTimeout(600);
    const t = (await page.evaluate(() => window.court.state())).t;
    ok(t > 0.3, 'phone: library play animates', `t=${t.toFixed(2)}`);
    await shot(page, 'court-phone.png');
    ok(errors.length === 0, 'phone: 0 console errors', errors.join(' | '));
    await ctx.close();
  }

  await browser.close();
  console.log(`\n${passed}/${passed + failed} court checks passed  (tmp: ${TMP})`);
  process.exit(failed ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
