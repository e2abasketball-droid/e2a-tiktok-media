// Parity: the browser core (src/core.js) must build the SAME forms and grades as tools/learn_assess/exam.py, and the same
// certificate codes as tools/learn_assess/certificate.py.   node interactive/learn-certify/tests/test_parity.js
const path = require('path');
const fs = require('fs');
const {execFileSync} = require('child_process');
const ROOT = path.resolve(__dirname, '..', '..', '..');
require(path.join(__dirname, '..', 'src', 'core.js'));
const C = globalThis.E2ACore;
let pass = 0, fail = 0;
const ok = (c, n, x = '') => { if (c) { pass++; } else { fail++; console.log('FAIL', n, x); } };
const py = execFileSync('python3', ['-I', path.join(__dirname, 'parity_dump.py')], {cwd: ROOT, maxBuffer: 64e6}).toString();
const D = JSON.parse(py);
ok(C.sha256('abc') === 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad', 'sha256 vector');
ok(C.hmacHex('key', 'The quick brown fox jumps over the lazy dog') === 'f7bc83f430538424b13298e6aa6fb143ef4d59a14946175997479dbc2d1a3cd8', 'hmac vector');
for (const [s, vals] of Object.entries(D.rng)) { const r = C.Rng(s); ok(vals.every((v) => Math.abs(r.next() - v) < 1e-15), 'rng ' + s); }
for (const c of D.cases) {
  const f = C.makeForm(D.bp, c.exam, c.seed, D.bank, c.previous);
  ok(JSON.stringify(f) === JSON.stringify(c.form), 'form ' + c.exam + ' ' + c.seed, f.form_id + ' vs ' + c.form.form_id);
  const g = C.grade(D.bp, c.form, c.answers, c.seconds, D.bank);
  const keep = (x) => JSON.stringify([x.pct, x.passed, x.fail_reasons, x.flags, x.competencies, x.strengths, x.improve, x.lessons_to_review, x.hard_pct, x.points]);
  ok(keep(g) === keep(c.grade), 'grade ' + c.exam + ' ' + c.seed, keep(g).slice(0, 300) + '\n' + keep(c.grade).slice(0, 300));
}
for (const r of D.records) ok(C.codeFor(r, r.key_source === 'demo' ? C.DEMO_KEY : D.test_dev_key) === r.code, 'cert code ' + r.cert_id);
console.log(`parity: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
