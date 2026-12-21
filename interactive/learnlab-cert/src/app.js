// E2A learnlab 7.2: Basketball IQ assessments + internal certificates (static prototype).
// Rules mirror tools/lab/learnlab/certify.py (the reference / server implementation). Test hook: window.__cert.
// ?clock=manual: clips do not animate (they show the freeze frame at once), so tests are deterministic.
(function () {
  'use strict';
  const D = window.E2A_CERT_DATA, K = window.E2ACourt;
  const manual = /[?&]clock=manual/.test(location.search);
  const app = document.getElementById('app');
  const LS = 'e2a_learnlab_cert_v1';
  const store = () => JSON.parse(localStorage.getItem(LS) || '{"attempts":{},"passed":{},"lastForm":{}}');
  const save = (s) => localStorage.setItem(LS, JSON.stringify(s));
  const el = (tag, attrs, ...kids) => { const e = document.createElement(tag); Object.assign(e, attrs || {}); kids.forEach((k) => e.append(k)); return e; };

  // ---------------------------------------------------------------- sha256 / hmac / base32 (pure JS: works on file://)
  function sha256(bytes) {
    const Kc = [0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5, 0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174, 0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da, 0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967, 0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85, 0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070, 0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3, 0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2];
    const H = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];
    const l = bytes.length, n = ((l + 9 + 63) >> 6) << 6, m = new Uint8Array(n);
    m.set(bytes); m[l] = 0x80; const bits = l * 8;
    for (let i = 0; i < 8; i++) m[n - 1 - i] = i < 4 ? (bits >>> (8 * i)) & 255 : 0;
    const w = new Uint32Array(64), r = (x, k) => (x >>> k) | (x << (32 - k));
    for (let o = 0; o < n; o += 64) {
      for (let i = 0; i < 16; i++) w[i] = (m[o + 4 * i] << 24) | (m[o + 4 * i + 1] << 16) | (m[o + 4 * i + 2] << 8) | m[o + 4 * i + 3];
      for (let i = 16; i < 64; i++) { const s0 = r(w[i - 15], 7) ^ r(w[i - 15], 18) ^ (w[i - 15] >>> 3), s1 = r(w[i - 2], 17) ^ r(w[i - 2], 19) ^ (w[i - 2] >>> 10); w[i] = (w[i - 16] + s0 + w[i - 7] + s1) | 0; }
      let [a, b, c, d, e, f, g, h] = H;
      for (let i = 0; i < 64; i++) {
        const t1 = (h + (r(e, 6) ^ r(e, 11) ^ r(e, 25)) + ((e & f) ^ (~e & g)) + Kc[i] + w[i]) | 0;
        const t2 = ((r(a, 2) ^ r(a, 13) ^ r(a, 22)) + ((a & b) ^ (a & c) ^ (b & c))) | 0;
        h = g; g = f; f = e; e = (d + t1) | 0; d = c; c = b; b = a; a = (t1 + t2) | 0;
      }
      H[0] = (H[0] + a) | 0; H[1] = (H[1] + b) | 0; H[2] = (H[2] + c) | 0; H[3] = (H[3] + d) | 0;
      H[4] = (H[4] + e) | 0; H[5] = (H[5] + f) | 0; H[6] = (H[6] + g) | 0; H[7] = (H[7] + h) | 0;
    }
    const out = new Uint8Array(32); H.forEach((x, i) => { out[4 * i] = x >>> 24; out[4 * i + 1] = (x >>> 16) & 255; out[4 * i + 2] = (x >>> 8) & 255; out[4 * i + 3] = x & 255; });
    return out;
  }
  const enc = (s) => new TextEncoder().encode(s);
  const hex = (b) => [...b].map((x) => x.toString(16).padStart(2, '0')).join('');
  function hmac(key, msg) {
    let k = key.length > 64 ? sha256(key) : key; const kk = new Uint8Array(64); kk.set(k);
    const ip = kk.map((x) => x ^ 0x36), op = kk.map((x) => x ^ 0x5c);
    const inner = sha256(new Uint8Array([...ip, ...msg]));
    return sha256(new Uint8Array([...op, ...inner]));
  }
  function base32(b) {
    const A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'; let bits = 0, v = 0, out = '';
    for (const x of b) { v = (v << 8) | x; bits += 8; while (bits >= 5) { out += A[(v >>> (bits - 5)) & 31]; bits -= 5; } }
    if (bits) out += A[(v << (5 - bits)) & 31];
    return out;
  }
  const pctStr = (p) => (Number.isInteger(p) ? p.toFixed(1) : String(p));   // == Python str(float)
  const canonical = (r) => [r.cert_id, r.name, r.level, r.date, pctStr(r.pct), r.form_id].join('|');
  function codeFor(rec) { const b = base32(hmac(enc(D.demo_key), enc(canonical(rec)))).slice(0, 12); return `${b.slice(0, 4)}-${b.slice(4, 8)}-${b.slice(8, 12)}`; }

  // ---------------------------------------------------------------- seeded randomness (form draw + option shuffle)
  function rng(seed) { let h = 2166136261; for (const c of seed) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } let a = h >>> 0;
    return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function shuffle(arr, r) { const a = arr.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }

  function makeForm(level, seed, previous) {
    const rule = D.rules[level], r = rng(`${level}:${seed}`), prev = new Set(previous || []);
    const own = D.pool.filter((p) => p.level === level);
    const rest = rule.pool_levels.slice(1).flatMap((lv) => D.pool.filter((p) => p.level === lv));
    // difficulty balance (mirrors certify.make_form): split at the median difficulty, shuffle each half, interleave hard/easy
    const balanced = (pool) => {
      const srt = pool.slice().sort((a, b) => (a.difficulty - b.difficulty) || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0));
      const h = Math.floor(srt.length / 2), easy = shuffle(srt.slice(0, h), r), hard = shuffle(srt.slice(h), r), out = [];
      for (let n = 0; n < Math.max(easy.length, hard.length); n++) { if (n < hard.length) out.push(hard[n]); if (n < easy.length) out.push(easy[n]); }
      return out;
    };
    const draw = (pool, k) => {
      const fresh = balanced(pool.filter((p) => !prev.has(p.id))), old = balanced(pool.filter((p) => prev.has(p.id)));
      const maxOld = prev.size ? Math.floor(rule.n_items * D.retake_max_overlap) : k;
      const pick = fresh.slice(0, k); return pick.concat(old.slice(0, Math.min(maxOld, k - pick.length)));
    };
    const kOwn = Math.min(own.length, Math.max(rule.min_own_level, rule.n_items - rest.length));
    let chosen = draw(own, kOwn); chosen = chosen.concat(draw(rest, rule.n_items - chosen.length));
    if (chosen.length < rule.n_items) throw new Error(`pool too small for ${level}`);
    chosen = shuffle(chosen, r);
    const items = chosen.map((p) => ({id: p.id, options: shuffle(p.options, r).map((o, i) => ({key: 'ABCD'[i], ...o}))}));
    const form_id = hex(sha256(enc(`form|${level}|${seed}|${items.map((i) => i.id).join(',')}`))).slice(0, 12);
    return {form_id, level, seed, items, rule};
  }
  function grade(form, answers, seconds) {
    let correct = 0;
    const rows = form.items.map((fi) => {
      const p = D.pool.find((q) => q.id === fi.id), key = answers[fi.id], opt = fi.options.find((o) => o.key === key);
      const ok = !!opt && opt.correct; correct += ok;
      return {id: fi.id, key, ok, right: fi.options.find((o) => o.correct).key, feedback: opt ? opt.feedback : 'No answer.', p};
    });
    const n = form.items.length, pct = Math.round(1000 * correct / n) / 10, flags = [];
    if (seconds != null && seconds / n < D.min_s_per_item) flags.push('TOO_FAST');
    const keys = form.items.map((fi) => answers[fi.id]);
    if (n >= 6 && new Set(keys).size === 1) flags.push('SAME_KEY_PATTERN');
    return {form_id: form.form_id, level: form.level, n, correct, pct, pass_pct: form.rule.pass_pct, passed: pct >= form.rule.pass_pct && !flags.length, flags, rows};
  }
  function canRetake(level, now) {
    const h = (store().attempts[level] || []).map((x) => new Date(x)).sort((a, b) => a - b);
    if (h.length && now - h[h.length - 1] < D.retake_wait_h * 3600e3) return [false, `Retake rule: wait ${D.retake_wait_h} h between attempts.`];
    if (h.filter((t) => now - t < 30 * 86400e3).length >= D.retake_max_30d) return [false, `Retake rule: max ${D.retake_max_30d} attempts per 30 days.`];
    return [true, 'ok'];
  }
  function issue(res, name, date) {
    const nm = name.trim().replace(/\s+/g, ' ').normalize('NFC');
    if (!nm || nm.length > 80) throw new Error('name must be 1-80 characters');
    const cert_id = hex(sha256(enc(`${res.form_id}|${nm}|${date}`))).slice(0, 10).toUpperCase();
    const rec = {cert_id, name: nm, level: res.level, title: D.titles[res.level], date, pct: res.pct, form_id: res.form_id, demo: true, disclaimer: D.disclaimer};
    rec.code = codeFor(rec);
    return rec;
  }

  // ---------------------------------------------------------------- court snapshot / clip
  function drawFrame(cv, f, focus, answer) {
    const ctx = cv.getContext('2d'), v = K.view(cv, 0.3); K.drawCourt(ctx, v);
    if (answer && answer.from && f.P[answer.from] && f.P[answer.to]) K.arrow(ctx, v, f.P[answer.from], f.P[answer.to], K.C.gold, null);
    if (answer && answer.rim && f.P[answer.from]) K.arrow(ctx, v, f.P[answer.from], [0, K.COURT.rimY + 0.3], K.C.gold, [6, 5]);
    for (const id in f.P) K.player(ctx, v, id, f.P[id], {halo: (focus || []).includes(id)});
    K.ball(ctx, v, f.B);
  }
  function playClip(cv, p, done) {
    const fr = p.clip, last = fr[fr.length - 1];
    if (manual) { drawFrame(cv, last, p.focus); done && done(); return; }
    let i = 0; const t0 = performance.now();
    const step = (now) => { i = Math.min(fr.length - 1, Math.floor((now - t0) / 100)); drawFrame(cv, fr[i], i === fr.length - 1 ? p.focus : []); if (i < fr.length - 1) requestAnimationFrame(step); else done && done(); };
    requestAnimationFrame(step);
  }
  function answerGeom(p) {
    const a = p.options.find((o) => o.correct).act, f = p.clip[p.clip.length - 1];
    if (a.startsWith('pass:')) return {from: f.h, to: a.split(':')[1]};
    if (a === 'shoot' || a === 'drive' || a === 'keep') return {from: f.h, rim: true};
    if (/^X\d$/.test(a)) { const own = Object.keys(f.P).find((k) => k === a); return own ? {from: a, to: null} : null; }
    return null;
  }

  // ---------------------------------------------------------------- screens
  const S = {view: 'home', level: null, form: null, idx: 0, answers: {}, t0: 0, result: null, rec: null, skipPrereq: false};
  function home() {
    S.view = 'home'; app.innerHTML = '';
    app.append(el('div', {className: 'card'}, el('h2', {textContent: 'E2A Basketball IQ'}),
      el('p', {textContent: 'Read real E2A plays, answer the decision, get an internal E2A certificate. Answers come from validated plays and are checked by the E2A decision simulator and Visual Intelligence.'}),
      el('p', {className: 'disc', textContent: D.disclaimer})));
    const st = store();
    for (const lv of Object.keys(D.rules)) {
      const r = D.rules[lv], n = D.pool.filter((p) => p.level === lv).length;
      const locked = r.requires && !st.passed[r.requires] && !S.skipPrereq;
      const b = el('button', {className: 'primary', textContent: st.passed[lv] ? 'Retake' : 'Start', disabled: !!locked});
      b.dataset.level = lv; b.addEventListener('click', () => content(lv));
      app.append(el('div', {className: 'card'}, el('h2', {textContent: D.titles[lv]}),
        el('div', {className: 'small', textContent: `${r.n_items} questions · pass ${r.pass_pct} % · pool ${n} ${lv} items` + (r.requires ? ` · requires ${D.titles[r.requires]}` : '') + (st.passed[lv] ? ` · PASSED ${st.passed[lv]}` : '')}),
        el('div', {className: 'row'}, b, locked ? el('span', {className: 'small', textContent: 'Locked: pass the previous level first.'}) : '')));
    }
    const cb = el('input', {type: 'checkbox', checked: S.skipPrereq, id: 'skip'}); cb.addEventListener('change', () => { S.skipPrereq = cb.checked; home(); });
    const reset = el('button', {textContent: 'Reset demo progress'}); reset.addEventListener('click', () => { localStorage.removeItem(LS); home(); });
    app.append(el('div', {className: 'card small'}, el('label', {}, cb, ' Reviewer mode: ignore prerequisites and retake waits'), ' ', reset));
  }
  function content(lv) {
    S.view = 'content'; S.level = lv; app.innerHTML = '';
    const pool = D.pool.filter((p) => D.rules[lv].pool_levels.includes(p.level));
    const concepts = [...new Set(pool.map((p) => p.concept))], lessons = [...new Set(pool.map((p) => p.learn).filter(Boolean))].sort();
    const [ok, why] = S.skipPrereq ? [true, ''] : canRetake(lv, new Date());
    const go = el('button', {className: 'primary', textContent: 'Start the assessment', disabled: !ok, id: 'startQuiz'});
    go.addEventListener('click', () => startQuiz(lv));
    app.append(el('div', {className: 'card'}, el('h2', {textContent: D.titles[lv] + ': what it covers'}),
      el('p', {textContent: `Concepts: ${concepts.join(', ')}.`}),
      el('p', {textContent: `Watch first (E2A Learn): ${lessons.join(', ') || 'see the Playbook player'}.`}),
      el('p', {className: 'small', textContent: `Each clip plays to the decision and freezes. Options are shuffled for every attempt and the questions are drawn at random from the pool. Answer at your own pace: answering faster than ${D.min_s_per_item} s per question on average, or with the same letter every time, is not certifiable. Retakes: ${D.retake_wait_h} h apart, max ${D.retake_max_30d} per 30 days, a different draw each time.`}),
      ok ? '' : el('p', {className: 'no', textContent: why}), el('div', {className: 'row'}, go, backBtn())));
  }
  function backBtn() { const b = el('button', {textContent: 'Back'}); b.addEventListener('click', home); return b; }
  function startQuiz(lv, seed) {
    const st = store();
    S.form = makeForm(lv, seed || String(Date.now()), st.lastForm[lv]); S.idx = 0; S.answers = {}; S.t0 = Date.now();
    st.lastForm[lv] = S.form.items.map((i) => i.id); save(st);
    question();
  }
  function question() {
    S.view = 'quiz'; app.innerHTML = '';
    const fi = S.form.items[S.idx], p = D.pool.find((q) => q.id === fi.id);
    const cv = el('canvas', {className: 'court', width: 600, height: 560});
    const opts = el('div', {});
    const next = el('button', {className: 'primary', textContent: S.idx === S.form.items.length - 1 ? 'Finish' : 'Next', disabled: true, id: 'next'});
    fi.options.forEach((o) => {
      const b = el('button', {className: 'opt', textContent: `${o.key}. ${o.label}`}); b.dataset.key = o.key;
      b.addEventListener('click', () => { S.answers[fi.id] = o.key; [...opts.children].forEach((c) => c.classList.toggle('chosen', c === b)); next.disabled = false; });
      opts.append(b);
    });
    next.addEventListener('click', () => { if (S.idx < S.form.items.length - 1) { S.idx++; question(); } else finish(); });
    app.append(el('div', {className: 'card'}, el('div', {className: 'small', textContent: `${D.titles[S.form.level]} · question ${S.idx + 1} of ${S.form.items.length} · freeze at ${p.freeze_t.toFixed(2)} s`}),
      cv, el('p', {textContent: p.prompt, style: 'font-weight:600'}), opts, next));
    // (learn5) the play id is not shown during the quiz: ids like lab-lm-wrong-v4 would give the answer away
    playClip(cv, p);
  }
  function finish(seconds) {
    const res = grade(S.form, S.answers, seconds != null ? seconds : (Date.now() - S.t0) / 1000);
    S.result = res;
    const st = store(); (st.attempts[res.level] = st.attempts[res.level] || []).push(new Date().toISOString());
    if (res.passed) st.passed[res.level] = new Date().toISOString().slice(0, 10);
    save(st);
    results();
  }
  function results() {
    S.view = 'results'; app.innerHTML = ''; const res = S.result;
    app.append(el('div', {className: 'card'}, el('h2', {textContent: `${res.correct} / ${res.n} · ${res.pct} %`}),
      el('p', {className: res.passed ? 'ok' : 'no', id: 'verdict', textContent: res.passed ? `PASS (needs ${res.pass_pct} %)` : `NOT PASSED (needs ${res.pass_pct} %)` + (res.flags.length ? ` · ${res.flags.join(', ')}: not certifiable` : '')})));
    res.rows.forEach((r, i) => {
      const cv = el('canvas', {className: 'court', width: 600, height: 560});
      const g = answerGeom(r.p); drawFrame(cv, r.p.clip[r.p.clip.length - 1], (r.p.visual.focus || []), g);
      app.append(el('div', {className: 'card'}, el('div', {className: r.ok ? 'ok' : 'no', textContent: `${i + 1}. ${r.ok ? 'Correct' : 'Wrong'} (you: ${r.key || '-'}, answer: ${r.right})`}),
        el('div', {textContent: r.p.prompt, style: 'font-weight:600'}), cv,
        el('p', {textContent: r.feedback}), el('p', {className: 'small', textContent: r.p.justification + (r.p.learn ? ` · Learn: ${r.p.learn}` : '') + ` · VI layers: ${r.p.visual.vi_layers.join(' + ')}`})));
    });
    const row = el('div', {className: 'row'});
    if (res.passed) { const b = el('button', {className: 'primary', textContent: 'Get my certificate', id: 'toCert'}); b.addEventListener('click', certForm); row.append(b); }
    row.append(backBtn()); app.append(el('div', {className: 'card'}, row));
  }
  function certForm() {
    S.view = 'cert'; app.innerHTML = '';
    const name = el('input', {type: 'text', placeholder: 'Your name as it should appear', id: 'name', maxLength: 80});
    const b = el('button', {className: 'primary', textContent: 'Create certificate', id: 'mkCert'});
    const out = el('div', {});
    b.addEventListener('click', () => { try { S.rec = issue(S.result, name.value, new Date().toISOString().slice(0, 10)); out.innerHTML = ''; out.append(...renderCert(S.rec)); } catch (e) { out.textContent = e.message; } });
    app.append(el('div', {className: 'card'}, el('h2', {textContent: 'Your certificate'}), name, ' ', b,
      el('p', {className: 'disc', textContent: 'DEMO: this page holds a placeholder key, so its code is stamped DEMO - NOT VALID. Real certificates are issued and verified by the E2A server (see CERTIFICATES.md).'}), out, backBtn()));
  }
  function renderCert(rec) {
    const cv = el('canvas', {id: 'certCanvas', width: 1754, height: 1240}), ctx = cv.getContext('2d');
    const C = K.C, W = cv.width, H = cv.height;
    ctx.fillStyle = C.navy; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = C.gold; ctx.lineWidth = 6; ctx.strokeRect(28, 28, W - 56, H - 56);
    ctx.strokeStyle = C.deep; ctx.lineWidth = 2; ctx.strokeRect(44, 44, W - 88, H - 88);
    const logo = document.querySelector('header img');
    const lh = 250, lw = lh * logo.naturalWidth / Math.max(1, logo.naturalHeight); try { ctx.drawImage(logo, (W - lw) / 2, 90, lw, lh); } catch (e) { /* not loaded */ }
    const t = (s, y, font, col) => { ctx.font = font; ctx.fillStyle = col; ctx.textAlign = 'center'; ctx.fillText(s, W / 2, y); };
    t('CERTIFICATE OF ACHIEVEMENT', 410, '600 34px Inter', C.gold);
    t(rec.title.toUpperCase(), 510, '80px Anton', C.white);
    t('awarded to', 590, '400 32px Inter', C.gold);
    t(rec.name, 690, '700 78px Inter', C.white);
    t(`Score ${rec.pct} %  ·  ${rec.date}  ·  Certificate ${rec.cert_id}`, 790, '400 32px Inter', C.white);
    t(`Verification code  ${rec.code}`, 850, '700 38px Inter', C.gold);
    t(rec.disclaimer, 1090, '400 24px Inter', '#C8CEDC');
    t('MORE THAN A GAME', 1140, '600 26px Inter', C.gold);
    ctx.save(); ctx.translate(W / 2, H / 2); ctx.rotate(-0.24); ctx.font = '120px Anton'; ctx.fillStyle = 'rgba(220,60,60,0.42)'; ctx.textAlign = 'center'; ctx.fillText('DEMO - NOT VALID', 0, 40); ctx.restore();
    const a = el('a', {textContent: 'Download PNG', download: `e2a-iq-${rec.level}-${rec.cert_id}.png`, href: cv.toDataURL('image/png'), id: 'dl'});
    const pre = el('pre', {className: 'small', id: 'record', textContent: JSON.stringify(rec, null, 1)});
    return [cv, a, pre];
  }

  window.__cert = {makeForm, grade, issue, codeFor, canonical, canRetake, sha256: (s) => hex(sha256(enc(s))), hmacHex: (k, m) => hex(hmac(enc(k), enc(m))),
    state: () => ({view: S.view, level: S.level, idx: S.idx, form: S.form && {form_id: S.form.form_id, items: S.form.items.map((i) => i.id)}, result: S.result && {pct: S.result.pct, passed: S.result.passed, flags: S.result.flags}, rec: S.rec}),
    startQuiz, finish, home, setSkip: (v) => { S.skipPrereq = v; }, data: D};
  home();
})();
