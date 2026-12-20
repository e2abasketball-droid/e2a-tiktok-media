// E2A Innovation Lab, Project 09: author ONE play on the Playbook Board with real mouse gestures, export it with the
// Export button (download), and save board screenshots. This is the "board -> JSON" half of Playbook to Video.
//   python3 interactive/playbook/build.py && NODE_PATH=$(npm root -g) node interactive/playbook/tests/author_lab_play.js OUT_DIR
// Play: "PnR switch or drop" (2-man pick-and-roll, two defensive reads). Generic coaching knowledge, REVIEW_REQUIRED (coach).
//   A  X5 switches onto the handler, X1 is left behind the roller -> O5 rolls with the small on his back: layup.
//   B  X5 drops, X1 chases over the top -> O1 pulls up in the gap (mid-range).
const {chromium} = require('playwright');
const fs = require('fs');
const path = require('path');

const HTML = 'file://' + path.resolve(__dirname, '..', 'dist', 'e2a-playbook-board.html');
const OUT = path.resolve(process.argv[2] || '/tmp/lab/playbook/author');
fs.mkdirSync(OUT, {recursive: true});

const scr = (page, x, y) => page.evaluate(([x, y]) => window.court.toScreen(x, y), [x, y]);
async function drag(page, from, to, via = []) {
  const a = await scr(page, ...from);
  await page.mouse.move(a[0], a[1]); await page.mouse.down();
  for (const p of [...via, to]) { const q = await scr(page, ...p); await page.mouse.move(q[0], q[1], {steps: 8}); }
  await page.mouse.up();
}
async function tap(page, p) { const a = await scr(page, ...p); await page.mouse.click(a[0], a[1]); }
const tool = (page, name) => page.click(`.tools button[data-tool="${name}"]`);
const step = (page, k) => page.click(`#steps button[data-step="${k}"]`);
async function stepDur(page, k, v) { await step(page, k); await page.fill('#stepDur', String(v)); await page.press('#stepDur', 'Tab'); }
async function read(page, cue, answer) {
  await page.fill('#readCue', cue); await page.press('#readCue', 'Tab');
  await page.fill('#readAnswer', answer); await page.press('#readAnswer', 'Tab');
}

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({acceptDownloads: true, viewport: {width: 1440, height: 940}, deviceScaleFactor: 1});
  const page = await ctx.newPage();
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(HTML); await page.evaluate(() => localStorage.clear()); await page.reload();
  await page.waitForSelector('#court .pl');
  await page.fill('#playName', 'PnR switch or drop'); await page.press('#playName', 'Tab');

  // step 1: set-up (Move tool): the big O5 at the right elbow, O3 in the left corner, their defenders follow
  await tool(page, 'move');
  await drag(page, [-6.8, 1.0], [2.4, 5.4]);    // O5
  await drag(page, [-5.6, 1.1], [1.9, 4.5]);    // X5
  await drag(page, [-5.2, 6.0], [-6.6, 1.2]);   // O3
  await drag(page, [-4.29, 5.22], [-5.7, 1.9]); // X3
  await stepDur(page, 0, 1.4);
  // step 1 -> 2: O5 sets the ball screen on X1's right hip; X5 steps up to the level of the screen
  await tool(page, 'screen'); await drag(page, [2.4, 5.4], [0.9, 7.5], [[1.7, 6.4]]);
  await tool(page, 'cut'); await drag(page, [1.9, 4.5], [0.9, 6.4], [[1.4, 5.5]]);
  // step 2 -> 3 (branch A): O1 comes off the screen, X5 switches onto him (between ball and rim), X1 takes the roller, O5 rolls
  await stepDur(page, 1, 1.6);
  await tool(page, 'dribble'); await drag(page, [0, 8.6], [2.8, 6.6], [[1.5, 8.2]]);
  await tool(page, 'cut');
  await drag(page, [0.9, 6.4], [3.3, 5.9]);                    // X5 switch onto the ball
  await drag(page, [0, 7.4], [-1.0, 5.0], [[-0.6, 6.4]]);      // X1 onto the roller (behind him)
  await drag(page, [0.9, 7.5], [-0.5, 3.6], [[0.3, 5.6]]);     // O5 roll
  // step 3 -> 4: O1 hits the seal, O5 steps in, X1 chases
  await stepDur(page, 2, 1.0);
  await tool(page, 'pass'); await drag(page, [2.8, 6.6], [-0.5, 3.6]);
  await tool(page, 'cut');
  await drag(page, [-0.5, 3.6], [-0.9, 2.6]);
  await drag(page, [-1.0, 5.0], [-1.3, 4.3]);
  await step(page, 3); await tool(page, 'shoot'); await tap(page, [-0.9, 2.6]);
  await read(page, 'X5 switches onto the ball', 'Roll: the small is behind the big, layup');
  await step(page, 2);
  await page.screenshot({path: path.join(OUT, 'board_A_step3.png')});

  // branch B from step 2: X5 drops, X1 chases over the top -> pull-up in the gap
  await step(page, 1);
  await page.click('#btnBranch');
  await tool(page, 'dribble'); await drag(page, [0, 8.6], [2.6, 6.4], [[1.5, 8.2]]);
  await tool(page, 'cut');
  await drag(page, [0.9, 6.4], [1.2, 4.0]);                   // X5 drop
  await drag(page, [0, 7.4], [1.0, 8.3], [[0.5, 8.6]]);       // X1 over the top, trailing
  await drag(page, [0.9, 7.5], [0.4, 4.6]);                   // O5 roll
  await step(page, 2); await tool(page, 'shoot'); await tap(page, [2.6, 6.4]);
  await read(page, 'X5 drops, X1 chases over the top', 'Pull up in the gap');
  await step(page, 1);
  await page.screenshot({path: path.join(OUT, 'board_compare_AB.png')});

  // export with the button (real download)
  const [dl] = await Promise.all([page.waitForEvent('download'), page.click('#btnExport')]);
  const file = path.join(OUT, await dl.suggestedFilename());
  await dl.saveAs(file);
  const statusText = await page.textContent('#status');
  const st = await page.evaluate(() => window.court.state());
  console.log('exported', file);
  console.log('status:', statusText.replace(/\n/g, ' | '));
  console.log('branches', st.doc.branches.map((b) => `${b.id}:${b.steps.length} steps`).join(', '), 'console errors', errors.length);
  if (errors.length) { console.log(errors.join('\n')); process.exitCode = 1; }
  await browser.close();
})();
