// E2A Learn Certify - core logic (no DOM): 1:1 port of tools/learn_assess/exam.py (forms, grading) and
// tools/learn_assess/certificate.py (canonical record + HMAC code). Parity is tested against Python (tests/test_parity.js).
// sha256 / hmac / base32 are copied from the Innovation Lab prototype interactive/learnlab-cert/src/app.js
// (branch claude/project-thread-r27ykq) - pure JS so the page works from file://.
(function (root) {
  'use strict';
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
    const k = key.length > 64 ? sha256(key) : key; const kk = new Uint8Array(64); kk.set(k);
    const ip = kk.map((x) => x ^ 0x36), op = kk.map((x) => x ^ 0x5c);
    const inner = sha256(new Uint8Array([...ip, ...msg]));
    return sha256(new Uint8Array([...op, ...inner]));
  }
  function base32(b) {
    const A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'; let bits = 0, v = 0, out = '';
    for (const x of b) { v = ((v << 8) | x) & 0xffff; bits += 8; while (bits >= 5) { out += A[(v >>> (bits - 5)) & 31]; bits -= 5; } }
    if (bits) out += A[(v << (5 - bits)) & 31];
    return out;
  }

  // ------------------------------------------------------------------ portable RNG (== exam.Rng)
  function fnv1a(s) { let h = 2166136261; for (const b of enc(s)) { h ^= b; h = Math.imul(h, 16777619) >>> 0; } return h >>> 0; }
  function Rng(seedStr) {
    let a = fnv1a(seedStr);
    const next = () => {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1) >>> 0;
      t = (t ^ ((t + (Math.imul(t ^ (t >>> 7), t | 61) >>> 0)) >>> 0)) >>> 0;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    const shuffle = (arr) => { const x = arr.slice(); for (let i = x.length - 1; i > 0; i--) { const j = Math.floor(next() * (i + 1)); [x[i], x[j]] = [x[j], x[i]]; } return x; };
    return {next, shuffle};
  }
  const DIFF = {1: 'easy', 2: 'easy', 3: 'medium', 4: 'hard', 5: 'hard'};
  const r1 = (x) => Math.floor(x * 10 + 0.5) / 10;
  const sortedKeys = (o) => Object.keys(o).sort();
  const cmpStr = (a, b) => (a < b ? -1 : a > b ? 1 : 0);

  function makeForm(bp, exId, seed, bank, previous, mode) {
    mode = mode || 'demo';
    const ex = bp.exams.find((e) => e.id === exId);
    const qs = bank.questions;
    const okRev = new Set(bp.eligible_review[mode]);
    const n = ex.items;
    const rng = Rng(ex.id + '|' + seed);
    const prev = new Set(previous || []);
    const capOld = prev.size ? Math.trunc(n * bp.retake.max_overlap_with_previous_form) : n;
    const lq = {};
    for (const lv of sortedKeys(ex.levels_from)) lq[lv] = Math.trunc(n * ex.levels_from[lv] + 0.5);
    let other = 0; for (const k of Object.keys(lq)) if (k !== ex.level) other += lq[k];
    lq[ex.level] = n - other;
    const pool = qs.filter((q) => q.level in lq && okRev.has(q.review)).sort((a, b) => cmpStr(a.id, b.id));
    let order = rng.shuffle(pool);
    order = order.filter((q) => !prev.has(q.id)).concat(order.filter((q) => prev.has(q.id)));
    const comps = [...new Set(pool.map((q) => q.competency))].sort();
    const share = {}; for (const c of comps) share[c] = pool.filter((q) => q.competency === c).length / pool.length;
    const bt = {}; for (const b of sortedKeys(ex.difficulty_mix)) bt[b] = Math.trunc(n * ex.difficulty_mix[b] + 0.5);
    const chosen = [], used = new Set(), fams = {}, cc = {}, cb = {}, cl = {};
    comps.forEach((c) => { cc[c] = 0; }); Object.keys(bt).forEach((b) => { cb[b] = 0; }); Object.keys(lq).forEach((l) => { cl[l] = 0; });
    const fmax = ex.family_max || 1; let old = 0;
    const can = (q) => !(used.has(q.id) || (fams[q.family] || 0) >= fmax || cl[q.level] >= lq[q.level] || (prev.has(q.id) && old >= capOld));
    const take = (q) => { chosen.push(q); used.add(q.id); fams[q.family] = (fams[q.family] || 0) + 1; cc[q.competency] += 1; cb[DIFF[q.difficulty]] += 1; cl[q.level] += 1; if (prev.has(q.id)) old += 1; };
    const bucketOk = (q) => cb[DIFF[q.difficulty]] < (bt[DIFF[q.difficulty]] || 0);
    for (const c of sortedKeys(ex.competency_min)) {
      while ((cc[c] || 0) < ex.competency_min[c]) {
        const cand = order.filter((q) => q.competency === c && can(q));
        if (!cand.length) throw new Error(ex.id + ': cannot meet the ' + c + ' minimum');
        take(cand.find(bucketOk) || cand[0]);
      }
    }
    while (chosen.length < n) {
      let best = null, bk = null;
      order.forEach((q, idx) => {
        if (!can(q)) return;
        const key = [bucketOk(q) ? 0 : 1, Math.trunc(10000 * cc[q.competency] / share[q.competency]), idx];
        if (!bk || key[0] < bk[0] || (key[0] === bk[0] && (key[1] < bk[1] || (key[1] === bk[1] && key[2] < bk[2])))) { best = q; bk = key; }
      });
      if (!best) break;
      take(best);
    }
    if (chosen.length < n) throw new Error(ex.id + ': pool too small');
    const items = rng.shuffle(chosen).map((q) => ({id: q.id, options: rng.shuffle(q.options.map((o) => o.id))}));
    const fid = hex(sha256(enc(ex.id + '|' + seed + '|' + items.map((i) => i.id).join(',')))).slice(0, 12);
    return {form_id: fid, exam: ex.id, seed: String(seed), mode, items};
  }

  function scoreItem(q, answer) {
    if (answer === undefined || answer === null) return 0;
    if (q.type === 'multi') {
      const right = new Set(q.options.filter((o) => o.correct).map((o) => o.id));
      const ch = new Set(answer);
      let hit = 0, bad = 0; ch.forEach((x) => (right.has(x) ? hit++ : bad++));
      return Math.max(0, (hit - bad) / right.size);
    }
    if (q.type === 'order') {
      const pos = {}; q.options.forEach((o) => { pos[o.id] = o.position; });
      const seq = answer.filter((a) => a in pos).map((a) => pos[a]);
      if (seq.length !== Object.keys(pos).length) return 0;
      let good = 0, tot = 0;
      for (let i = 0; i < seq.length; i++) for (let j = i + 1; j < seq.length; j++) { tot++; if (seq[i] < seq[j]) good++; }
      return Math.max(0, 2 * good / tot - 1);
    }
    return q.options.some((o) => o.id === answer && o.correct) ? 1 : 0;
  }

  function grade(bp, form, answers, seconds, bank) {
    const ex = bp.exams.find((e) => e.id === form.exam);
    const by = {}; bank.questions.forEach((q) => { by[q.id] = q; });
    const rows = [], perC = {}, hard = [0, 0];
    for (const it of form.items) {
      const q = by[it.id];
      const s = Math.floor(scoreItem(q, answers[it.id]) * 10000 + 0.5) / 10000;
      rows.push({id: q.id, score: s, competency: q.competency, concepts: q.concepts, lessons: q.lessons, lesson_refs: q.lesson_refs || [], difficulty: q.difficulty});
      perC[q.competency] = perC[q.competency] || [0, 0]; perC[q.competency][0] += s; perC[q.competency][1] += 1;
      if (q.difficulty >= 4) { hard[0] += s; hard[1] += 1; }
    }
    const n = rows.length; const pts = rows.reduce((a, r) => a + r.score, 0);
    const pct = n ? r1(100 * pts / n) : 0;
    const comp = {}; for (const c of Object.keys(perC).sort()) comp[c] = {pct: r1(100 * perC[c][0] / perC[c][1]), items: perC[c][1]};
    const rule = ex.pass, reasons = [];
    if (pct < rule.overall_pct) reasons.push(`overall ${pct.toFixed(1)} % < ${rule.overall_pct} %`);
    for (const [c, v] of Object.entries(comp)) if (v.items >= rule.competency_rule_min_items && v.pct < rule.competency_min_pct) reasons.push(`${c} ${v.pct.toFixed(1)} % < ${rule.competency_min_pct} %`);
    const hardPct = hard[1] ? r1(100 * hard[0] / hard[1]) : null;
    if (rule.hard_items_min_pct && hard[1] && hardPct < rule.hard_items_min_pct) reasons.push(`hard items ${hardPct.toFixed(1)} % < ${rule.hard_items_min_pct} %`);
    const flags = [], ag = bp.anti_guessing;
    if (seconds !== null && seconds !== undefined && n && seconds / n < ag.min_seconds_per_item) flags.push('TOO_FAST');
    const singles = form.items.filter((it) => typeof answers[it.id] === 'string');
    if (singles.length >= ag.same_key_pattern_min_items) {
      const letters = singles.filter((it) => it.options.includes(answers[it.id])).map((it) => it.options.indexOf(answers[it.id]));
      if (letters.length && new Set(letters).size === 1) flags.push('SAME_KEY_PATTERN');
    }
    const strengths = Object.keys(comp).filter((c) => comp[c].pct >= 80);
    const improve = Object.keys(comp).sort((a, b) => comp[a].pct - comp[b].pct || cmpStr(a, b)).filter((c) => comp[c].pct < 75);
    const review = {};
    for (const r of rows) if (r.score < 1) for (const l of r.lessons.slice(0, 1)) {
      const e = review[l] = review[l] || {lesson: l, missed: 0, refs: []}; e.missed += 1;
      for (const ref of r.lesson_refs) if (ref.master_time_s !== null && ref.master_time_s !== undefined && e.refs.length < 3) e.refs.push({t: ref.master_time_s, chapter: ref.chapter || null});
    }
    const lessons = Object.values(review).sort((a, b) => b.missed - a.missed || cmpStr(a.lesson, b.lesson)).slice(0, 8);
    return {form_id: form.form_id, exam: ex.id, level: ex.level, n, points: Math.floor(pts * 1000 + 0.5) / 1000, pct, competencies: comp,
      hard_pct: hardPct, passed: !reasons.length && !flags.length, fail_reasons: reasons, flags, certifiable: !flags.length, strengths, improve, lessons_to_review: lessons, rows};
  }

  // ------------------------------------------------------------------ certificate record (== certificate.py)
  const FIELDS = ['cert_id', 'name', 'exam', 'level', 'evaluation', 'date', 'pct', 'form_id', 'key_source', 'demo'];
  const DEMO_KEY = 'E2A-LEARN-DEMO-KEY-NOT-SECRET';
  function canonical(rec) {
    const v = Object.assign({}, rec, {pct: Number(rec.pct).toFixed(1), demo: rec.demo ? '1' : '0'});
    return FIELDS.map((k) => String(v[k])).join('|');
  }
  function codeFor(rec, key) {
    const b = base32(hmac(enc(key || DEMO_KEY), enc(canonical(rec)))).slice(0, 16);
    return [0, 4, 8, 12].map((i) => b.slice(i, i + 4)).join('-');
  }
  function verify(rec, key) { return codeFor(rec, key) === String(rec.code || '').toUpperCase(); }

  root.E2ACore = {sha256: (s) => hex(sha256(enc(s))), hmacHex: (k, m) => hex(hmac(enc(k), enc(m))), Rng, fnv1a, makeForm, scoreItem,
    grade, canonical, codeFor, verify, DEMO_KEY, sha256raw: sha256, hex, enc};
})(typeof window !== 'undefined' ? window : globalThis);
