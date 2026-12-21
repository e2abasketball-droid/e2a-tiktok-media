// E2A Learn Certify (V005 prototype): pick level -> exam -> autograde -> results -> DEMO certificate.
// Logic lives in core.js (1:1 with tools/learn_assess/exam.py + certificate.py). Origin: extends the Innovation Lab prototype
// interactive/learnlab-cert (crypto helpers, DEMO-key idea) with the V005 bank, blueprints, item types and grading.
// URL params for tests: ?clock=manual (clips jump to the freeze frame), ?now=ISO (fixed clock), ?seed=xyz (fixed form seed).
(function () {
  'use strict';
  const D = window.E2A_CERTIFY, C = window.E2ACore, K = window.E2ACourt;
  const Q = {}; D.bank.questions.forEach((q) => { Q[q.id] = q; });
  const qs = new URLSearchParams(location.search);
  const manual = qs.get('clock') === 'manual';
  const now = () => (qs.get('now') ? new Date(qs.get('now')).getTime() : Date.now());
  const LS = 'e2a_learn_certify_v1';
  const store = () => JSON.parse(localStorage.getItem(LS) || '{"attempts":{},"passed":{},"unlock":false,"ignoreWait":false}');
  const save = (s) => localStorage.setItem(LS, JSON.stringify(s));
  const app = document.getElementById('app');
  const el = (tag, attrs, ...kids) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(attrs || {})) { if (v === null || v === undefined || v === false) continue; if (k === 'html') e.innerHTML = v; else if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else if (k === 'class') e.className = v; else e.setAttribute(k, v); } kids.flat().forEach((x) => x !== null && x !== undefined && e.append(x)); return e; };
  const S = {view: 'home', form: null, i: 0, answers: {}, t0: 0, result: null, cert: null, stopClip: null, timer: null};
  const EX = (id) => D.exams.exams.find((e) => e.id === id);
  const LV = {L1: 'Foundation', L2: 'Intermediate', L3: 'Advanced'};
  const CMP = D.bank.competencies;
  const fmtT = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
  const letter = (n) => 'ABCDEF'[n];

  function go(view) { if (S.stopClip) S.stopClip(); S.stopClip = null; S.view = view; render(); window.scrollTo(0, 0); }
  function render() { app.innerHTML = ''; ({home, intro, question, results, certificate, verify})[S.view](); }

  // ---------------------------------------------------------------- eligibility
  function status(exId) {
    const ex = EX(exId), st = store();
    if (ex.prerequisite && !st.passed[ex.prerequisite] && !st.unlock) return {ok: false, why: `Pass ${EX(ex.prerequisite).name.split(' - ')[1]} first.`};
    const att = (st.attempts[exId] || []).map((a) => a.t).sort((a, b) => a - b);
    const R = D.exams.retake;
    if (!st.ignoreWait && att.length && now() - att[att.length - 1] < R.wait_hours * 3600e3) return {ok: false, why: `Retake available ${R.wait_hours} h after your last attempt.`};
    const recent = att.filter((t) => now() - t < 30 * 864e5);
    if (!st.ignoreWait && recent.length >= R.max_attempts_per_30_days) return {ok: false, why: `Maximum ${R.max_attempts_per_30_days} attempts per 30 days.`};
    return {ok: true};
  }

  // ---------------------------------------------------------------- views
  function home() {
    const st = store();
    app.append(el('section', {class: 'hero'},
      el('h1', {}, 'Develop your Basketball IQ.'), el('p', {}, 'Understand the game. Make better decisions.'),
      el('p', {class: 'small'}, `Three internal E2A evaluations built from ${D.bank.questions.length} questions: real situations from the E2A Learn masterclasses, court diagrams, rotations, sequences and FIBA rules.`)));
    const grid = el('div', {class: 'levels'});
    for (const ex of D.exams.exams) {
      const s = status(ex.id), passed = st.passed[ex.id];
      grid.append(el('div', {class: 'card lv'},
        el('div', {class: 'n'}, `LEVEL ${ex.level.slice(1)}`), el('h3', {}, LV[ex.level]),
        el('div', {class: 'meta', html: `<b>${ex.items}</b> questions · <b>${ex.minutes}</b> min<br>Pass: <b>${ex.pass.overall_pct} %</b> overall and no competency below <b>${ex.pass.competency_min_pct} %</b>${ex.pass.hard_items_min_pct ? `, ${ex.pass.hard_items_min_pct} % on hard items` : ''}<br>Price: <b>TBD</b>`}),
        passed ? el('p', {class: 'ok small'}, `Passed (${passed.pct} %) · DEMO`) : null,
        s.ok ? null : el('p', {class: 'warn small'}, s.why),
        el('div', {class: 'row'}, el('button', {class: 'primary', 'data-exam': ex.id, onclick: () => { S.exam = ex.id; go('intro'); }}, s.ok ? 'Start' : 'Details'))));
    }
    app.append(grid);
    app.append(el('div', {class: 'disc'}, D.exams.disclaimer));
    app.append(el('div', {class: 'row'},
      el('button', {class: 'ghost', onclick: () => go('verify')}, 'Verify a certificate'),
      el('button', {class: 'ghost', id: 'unlock', onclick: () => { const s = store(); s.unlock = true; s.ignoreWait = true; save(s); render(); }}, st.unlock ? 'Demo: all levels unlocked' : 'Demo: unlock all levels'),
      el('button', {class: 'ghost', onclick: () => { localStorage.removeItem(LS); render(); }}, 'Reset demo data')));
  }

  function intro() {
    const ex = EX(S.exam), s = status(ex.id);
    const pool = D.bank.questions.filter((q) => q.level in ex.levels_from);
    const comps = Object.keys(ex.competency_min).map((c) => el('li', {}, `${CMP[c]} (at least ${ex.competency_min[c]})`));
    app.append(el('h2', {}, ex.name),
      el('div', {class: 'card'}, el('p', {}, `${ex.items} questions in ${ex.minutes} minutes, drawn at random from ${pool.length} items. Every attempt is a different form.`),
        el('p', {class: 'small'}, 'Question types: decisions, freeze frames, tap the open player, spot the mistake, predict the play, multi-select, put the movements in order, rules.'),
        el('ul', {class: 'small'}, comps),
        el('p', {class: 'small'}, ex.pass_reasoning),
        el('p', {class: 'small'}, `Retakes: ${D.exams.retake.policy}`)),
      el('div', {class: 'row'}, el('button', {onclick: () => go('home')}, 'Back'),
        el('button', {class: 'primary', id: 'begin', disabled: s.ok ? null : 'disabled', onclick: begin}, s.ok ? 'Begin the evaluation' : s.why)));
    if (!s.ok) app.querySelector('#begin').disabled = true;
  }

  function begin() {
    const st = store();
    const prev = (st.attempts[S.exam] || []).slice(-1)[0];
    const seed = qs.get('seed') || `${now()}-${Math.floor(Math.random() * 1e9)}`;
    S.form = C.makeForm(D.exams, S.exam, seed, D.bank, prev ? prev.ids : null, 'demo');
    S.i = 0; S.answers = {}; S.t0 = now(); S.result = null; S.cert = null;
    go('question');
  }

  function media(q) {
    const box = el('div', {class: 'media'});
    if (D.clips[q.id] && (q.type === 'animation' || q.type === 'error_spot')) {
      const cv = el('canvas', {class: 'court'});
      const btn = el('button', {class: 'ghost', onclick: () => { if (S.stopClip) S.stopClip(); S.stopClip = K.play(cv, D.clips[q.id], {instant: manual}); }}, 'Replay the clip');
      box.append(cv, el('div', {class: 'row', style: 'justify-content:center'}, btn));
      setTimeout(() => { S.stopClip = K.play(cv, D.clips[q.id], {instant: manual}); }, 0);
    } else if (D.svg[q.id]) {
      box.innerHTML = D.svg[q.id];
    } else return null;
    return box;
  }

  function question() {
    const ex = EX(S.form.exam), it = S.form.items[S.i], q = Q[it.id];
    const el0 = (now() - S.t0) / 1000;
    const left = Math.max(0, ex.minutes * 60 - el0);
    app.append(el('div', {class: 'top'}, el('span', {}, `${ex.name.split(' - ')[1]} · Question ${S.i + 1} / ${S.form.items.length}`), el('span', {id: 'clock'}, `⏱ ${fmtT(left)}`)),
      el('div', {class: 'bar'}, el('i', {style: `width:${100 * S.i / S.form.items.length}%`})));
    const card = el('div', {class: 'card'});
    if (q.context) card.append(el('p', {class: 'ctx'}, q.context));
    card.append(el('p', {class: 'stem'}, q.stem));
    const hint = {multi: 'Select every correct answer.', order: 'Tap the steps in the order they happen.', hotspot: 'Choose the player or the spot.'}[q.type];
    if (hint) card.append(el('p', {class: 'small'}, hint));
    const m = media(q); if (m) card.append(m);
    const opts = it.options.map((id) => q.options.find((o) => o.id === id));
    const area = el('div', {});
    const nextBtn = el('button', {class: 'primary', id: 'next', onclick: next}, S.i + 1 < S.form.items.length ? 'Next' : 'Finish');
    function refresh() {
      area.innerHTML = '';
      const a = S.answers[q.id];
      if (q.type === 'order') {
        const seq = a || [];
        opts.forEach((o, n) => area.append(el('button', {class: 'opt' + (seq.includes(o.id) ? ' sel' : ''), 'data-opt': o.id, disabled: seq.includes(o.id) ? 'disabled' : null,
          onclick: () => { S.answers[q.id] = seq.concat([o.id]); refresh(); }}, el('span', {class: 'k'}, seq.includes(o.id) ? String(seq.indexOf(o.id) + 1) : '·'), el('span', {}, o.text))));
        area.append(el('div', {class: 'row'}, el('button', {class: 'ghost', onclick: () => { S.answers[q.id] = seq.slice(0, -1); refresh(); }}, 'Undo'),
          el('button', {class: 'ghost', onclick: () => { delete S.answers[q.id]; refresh(); }}, 'Reset')));
        area.querySelectorAll('button[disabled]').forEach((b) => b.removeAttribute('disabled'));
        nextBtn.disabled = seq.length !== opts.length;
      } else {
        opts.forEach((o, n) => {
          const sel = q.type === 'multi' ? (a || []).includes(o.id) : a === o.id;
          area.append(el('button', {class: 'opt' + (sel ? ' sel' : ''), 'data-opt': o.id, onclick: () => {
            if (q.type === 'multi') { const cur = new Set(S.answers[q.id] || []); cur.has(o.id) ? cur.delete(o.id) : cur.add(o.id); S.answers[q.id] = [...cur]; } else S.answers[q.id] = o.id;
            refresh(); }}, el('span', {class: 'k'}, letter(n)), el('span', {}, o.text)));
        });
        nextBtn.disabled = !(q.type === 'multi' ? (a || []).length : a);
      }
    }
    refresh();
    card.append(area);
    app.append(card, el('div', {class: 'row right'}, el('button', {class: 'ghost', onclick: () => { if (confirm('Leave the evaluation? This attempt will be graded as it is.')) finish(); }}, 'End now'), nextBtn));
    clearInterval(S.timer);
    S.timer = setInterval(() => { const c = document.getElementById('clock'); const l = Math.max(0, ex.minutes * 60 - (now() - S.t0) / 1000); if (c) c.textContent = `⏱ ${fmtT(l)}`; if (l <= 0 && !manual) finish(); }, 1000);
  }

  function next() { if (S.i + 1 < S.form.items.length) { S.i += 1; go('question'); } else finish(); }

  function finish(secondsOverride) {
    clearInterval(S.timer);
    const secs = typeof secondsOverride === 'number' ? secondsOverride : (now() - S.t0) / 1000;
    S.result = C.grade(D.exams, S.form, S.answers, secs, D.bank);
    const st = store();
    (st.attempts[S.form.exam] = st.attempts[S.form.exam] || []).push({t: now(), form_id: S.form.form_id, ids: S.form.items.map((i) => i.id), pct: S.result.pct, passed: S.result.passed});
    if (S.result.passed) st.passed[S.form.exam] = {pct: S.result.pct, form_id: S.form.form_id};
    save(st);
    go('results');
  }

  function results() {
    const r = S.result, ex = EX(r.exam);
    const verdict = r.passed ? el('span', {class: 'ok'}, 'PASSED') : r.flags.length ? el('span', {class: 'warn'}, 'NOT CERTIFIABLE') : el('span', {class: 'no'}, 'NOT PASSED YET');
    app.append(el('h2', {}, ex.name), el('div', {class: 'card'}, el('div', {class: 'row'}, el('span', {class: 'big', id: 'score'}, `${r.pct.toFixed(1)} %`), el('h3', {id: 'verdict'}, verdict)),
      r.fail_reasons.length ? el('p', {class: 'small'}, 'Why: ' + r.fail_reasons.join(' · ')) : null,
      r.flags.length ? el('p', {class: 'small warn'}, 'Flags: ' + r.flags.join(', ') + ' (answers too fast or the same letter every time: no certificate from this attempt).') : null,
      el('p', {class: 'small'}, `Pass rule: ${ex.pass.overall_pct} % overall and no competency below ${ex.pass.competency_min_pct} %${ex.pass.hard_items_min_pct ? `, ${ex.pass.hard_items_min_pct} % on hard items` : ''}.`)));
    const comp = el('div', {class: 'card'}, el('h3', {}, 'Competencies'));
    for (const [c, v] of Object.entries(r.competencies)) comp.append(el('div', {class: 'comp'}, el('div', {class: 'l'}, el('span', {}, CMP[c]), el('span', {class: v.pct < ex.pass.competency_min_pct ? 'no' : v.pct >= 80 ? 'ok' : ''}, `${v.pct.toFixed(0)} % (${v.items})`)), el('div', {class: 'bar'}, el('i', {style: `width:${v.pct}%`}))));
    comp.append(el('p', {class: 'small'}, 'Strengths: ' + (r.strengths.map((c) => CMP[c]).join(', ') || '-')), el('p', {class: 'small'}, 'To improve: ' + (r.improve.map((c) => CMP[c]).join(', ') || '-')));
    app.append(comp);
    if (r.lessons_to_review.length) {
      const L = el('div', {class: 'card', id: 'lessons'}, el('h3', {}, 'Lessons to review'));
      for (const l of r.lessons_to_review) L.append(el('p', {class: 'small'}, el('b', {}, `${l.lesson} · ${D.lessons[l.lesson] || ''}`), ` - ${l.missed} missed` + (l.refs.length ? ' · at ' + l.refs.map((x) => fmtT(x.t) + (x.chapter ? ` (${x.chapter.toLowerCase()})` : '')).join(', ') : '')));
      app.append(L);
    }
    const rev = el('div', {class: 'card'}, el('h3', {}, 'Review every question'));
    S.form.items.forEach((it, n) => {
      const q = Q[it.id], a = S.answers[q.id], row = r.rows[n];
      const yours = q.type === 'order' ? (a || []).map((x) => q.options.find((o) => o.id === x).text).join(' → ') : [].concat(a || []).map((x) => q.options.find((o) => o.id === x).text).join(' + ');
      const right = q.type === 'order' ? q.options.slice().sort((x, y) => x.position - y.position).map((o) => o.text).join(' → ') : q.options.filter((o) => o.correct).map((o) => o.text).join(' + ');
      rev.append(el('details', {class: 'review'}, el('summary', {}, el('span', {class: row.score >= 1 ? 'ok' : row.score > 0 ? 'warn' : 'no'}, row.score >= 1 ? '✓ ' : row.score > 0 ? '½ ' : '✗ '), `${n + 1}. ${q.stem}`),
        el('p', {class: 'small'}, el('b', {}, 'Your answer: '), yours || '(none)'), el('p', {class: 'small'}, el('b', {}, 'Correct: '), right),
        el('ul', {class: 'small'}, q.options.map((o) => el('li', {}, `${o.text}: ${o.why}`))),
        el('p', {class: 'small'}, q.explanation), el('p', {class: 'small'}, `Source: ${q.source} · ${q.review}`)));
    });
    app.append(rev);
    const actions = el('div', {class: 'row'}, el('button', {onclick: () => go('home')}, 'Home'));
    if (r.passed) {
      const name = el('input', {type: 'text', id: 'name', value: 'Alex Example', 'aria-label': 'Name (fictitious, demo)'});
      app.append(el('div', {class: 'card'}, el('h3', {}, 'DEMO certificate'), el('p', {class: 'small'}, 'Development build: use a fictitious name only. The certificate is stamped DEMO – NOT VALID.'), name,
        el('div', {class: 'row', style: 'margin-top:8px'}, el('button', {class: 'primary', id: 'makeCert', onclick: () => { S.cert = issue(name.value); go('certificate'); }}, 'Create DEMO certificate'))));
    }
    app.append(actions);
  }

  function issue(name) {
    const ex = EX(S.result.exam);
    const n = String(name || '').normalize('NFC').split(/\s+/).filter(Boolean).join(' ').slice(0, 60) || 'Alex Example';
    const date = new Date(now()).toISOString().slice(0, 10);
    const STATEMENT = D.statements;
    const rec = {cert_id: 'E2A-' + ex.level + '-' + C.sha256(`${S.result.form_id}|${n}|${date}`).slice(0, 8).toUpperCase(), name: n, exam: ex.id, level: ex.level,
      evaluation: ex.name, date, pct: S.result.pct, form_id: S.result.form_id, key_source: 'demo', demo: true,
      statement: `passed the ${ex.name}, an internal E2A assessment of demonstrated knowledge of ${STATEMENT[ex.level]}.`, disclaimer: D.cert_disclaimer};
    rec.code = C.codeFor(rec, C.DEMO_KEY);
    return rec;
  }

  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  function certSvg(rec) {
    const W = 1123, H = 794, lh = 148;
    const lines = []; let cur = '';
    for (const w of rec.statement.split(' ')) { if (cur.length + w.length > 92) { lines.push(cur); cur = w; } else cur = (cur + ' ' + w).trim(); }
    lines.push(cur);
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" id="certSvg">
<rect width="${W}" height="${H}" fill="#0B1C3D"/><rect x="22" y="22" width="${W - 44}" height="${H - 44}" fill="none" stroke="#C9A24D" stroke-width="4"/>
<rect x="34" y="34" width="${W - 68}" height="${H - 68}" fill="none" stroke="#A9842F" stroke-width="1.5"/>
<image x="${(W - 170) / 2}" y="52" width="170" height="${lh}" href="data:image/png;base64,${D.logo}"/>
<text x="${W / 2}" y="${88 + lh}" text-anchor="middle" font-family="Inter,Arial" font-size="15" letter-spacing="4" fill="#C9A24D" font-weight="600">E2A BASKETBALL IQ CERTIFICATIONS · INTERNAL EVALUATION</text>
<text x="${W / 2}" y="${150 + lh}" text-anchor="middle" font-family="Anton,Impact" font-size="58" fill="#fff">BASKETBALL IQ · ${LV[rec.level].toUpperCase()}</text>
<text x="${W / 2}" y="${192 + lh}" text-anchor="middle" font-family="Inter,Arial" font-size="18" fill="#C9A24D">This certifies that</text>
<text x="${W / 2}" y="${248 + lh}" text-anchor="middle" font-family="Anton,Impact" font-size="50" fill="#fff">${esc(rec.name)}</text>
${lines.map((l, n) => `<text x="${W / 2}" y="${284 + lh + 24 * n}" text-anchor="middle" font-family="Inter,Arial" font-size="17" fill="#fff">${esc(l)}</text>`).join('')}
<text x="${W / 2}" y="${360 + lh}" text-anchor="middle" font-family="Inter,Arial" font-size="16" fill="#fff">Score ${Number(rec.pct).toFixed(1)} %  ·  ${rec.date}  ·  Certificate ID ${rec.cert_id}</text>
<text x="${W / 2}" y="${392 + lh}" text-anchor="middle" font-family="Inter,Arial" font-size="20" font-weight="700" fill="#C9A24D">Verification code ${rec.code}</text>
<text x="${W / 2}" y="${416 + lh}" text-anchor="middle" font-family="Inter,Arial" font-size="12" fill="#B9C3D6">Verify: E2A Learn Certify prototype → Verify (recomputes the code from the record; demo key)</text>
<text x="${W / 2}" y="${H - 92}" text-anchor="middle" font-family="Inter,Arial" font-size="12" font-weight="700" fill="#E5483A">DEMO certificate for a fictitious person, produced during development. It certifies nothing.</text>
<text x="${W / 2}" y="${H - 70}" text-anchor="middle" font-family="Inter,Arial" font-size="12.5" fill="#C8CEDC">${esc(rec.disclaimer)}</text>
<text x="${W / 2}" y="${H - 48}" text-anchor="middle" font-family="Anton,Impact" font-size="16" letter-spacing="3" fill="#C9A24D">MORE THAN A GAME</text>
<g transform="rotate(-18 ${W / 2} ${H / 2})" opacity="0.82"><rect x="${W / 2 - 380}" y="${H / 2 - 70}" width="760" height="140" fill="none" stroke="#E5483A" stroke-width="8" rx="10"/>
<text x="${W / 2}" y="${H / 2 + 34}" text-anchor="middle" font-family="Anton,Impact" font-size="96" fill="#E5483A" fill-opacity="0.85">DEMO – NOT VALID</text></g></svg>`;
  }

  function certificate() {
    const rec = S.cert, svg = certSvg(rec);
    const dl = (name, blob) => { const a = el('a', {href: URL.createObjectURL(blob), download: name}); document.body.append(a); a.click(); a.remove(); };
    app.append(el('h2', {}, 'DEMO certificate'), el('div', {class: 'card cert', html: svg}),
      el('div', {class: 'row'},
        el('button', {onclick: () => dl(rec.cert_id + '.svg', new Blob([svg], {type: 'image/svg+xml'}))}, 'Download SVG'),
        el('button', {onclick: () => { const img = new Image(); img.onload = () => { const cv = document.createElement('canvas'); cv.width = 2246; cv.height = 1588; cv.getContext('2d').drawImage(img, 0, 0, 2246, 1588); cv.toBlob((b) => dl(rec.cert_id + '.png', b)); }; img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg); }}, 'Download PNG'),
        el('button', {onclick: () => dl(rec.cert_id + '.json', new Blob([JSON.stringify(rec, null, 2)], {type: 'application/json'}))}, 'Download record (JSON)'),
        el('button', {class: 'ghost', onclick: () => { S.verifyPrefill = JSON.stringify(rec, null, 2); go('verify'); }}, 'Verify it'),
        el('button', {onclick: () => go('home')}, 'Home')),
      el('div', {class: 'disc'}, 'How verification works: the code is an HMAC-SHA256 of the record fields. This offline demo uses a PUBLIC demo key, so anyone could forge it - that is why it says DEMO – NOT VALID. In production the code (or an Ed25519 signature) is created on a server with a secret key and checked on a public verify page by certificate ID. See docs/e2a-learn/assessments/CERTIFICATES.md.'));
  }

  function verify() {
    const ta = el('textarea', {id: 'rec', placeholder: 'Paste the certificate record (JSON)'}); ta.value = S.verifyPrefill || '';
    const key = el('input', {type: 'text', id: 'key', value: C.DEMO_KEY, 'aria-label': 'key'});
    const out = el('p', {id: 'verifyOut', class: 'big', style: 'font-size:28px'});
    app.append(el('h2', {}, 'Verify a certificate'), el('div', {class: 'card'}, el('p', {class: 'small'}, 'Recomputes the verification code from the record. Demo key by default; records issued by tools/learn_assess/certificate.py with the DEV key need that key (never published).'),
      ta, el('p', {class: 'small'}, 'Key'), key, el('div', {class: 'row', style: 'margin-top:8px'}, el('button', {class: 'primary', id: 'doVerify', onclick: () => {
        try { const rec = JSON.parse(ta.value); const ok = C.verify(rec, key.value); out.textContent = ok ? `VALID record · ${rec.cert_id} · ${rec.demo ? 'DEMO – NOT VALID as a certificate' : ''}` : 'INVALID'; out.className = 'big ' + (ok ? 'ok' : 'no'); } catch (e) { out.textContent = 'INVALID (not a record)'; out.className = 'big no'; }
      }}, 'Verify'), el('button', {onclick: () => go('home')}, 'Home')), out));
  }

  // ---------------------------------------------------------------- test hook
  window.__certify = {S, D, C, Q, go, begin, finish, issue, certSvg, store,
    correctAnswer: (id) => { const q = Q[id]; if (q.type === 'multi') return q.options.filter((o) => o.correct).map((o) => o.id); if (q.type === 'order') return q.options.slice().sort((a, b) => a.position - b.position).map((o) => o.id); return q.options.find((o) => o.correct).id; }};
  render();
})();
