/* E2A Learn SITE V005: 2 sections (LEARN + CERTIFICATIONS), single-file offline prototype.
   Data embedded by build.py; state + DEMO entitlements in localStorage. Patterns reused from interactive/learn-platform
   (V2: hash router, esc, localStorage store, ARIA tabs) and the Innovation Lab learnlab-cert (seeded form draw,
   difficulty-balanced forms, option shuffle, anti-guessing flags, retake rules, DEMO stamp). No network calls. */
(() => {
  'use strict';
  const D = JSON.parse(document.getElementById('data').textContent);
  const KEY = 'e2a_learn_site_v1';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const main = $('#main');
  const LES = new Map(D.lessons.map((l) => [l.id, l]));
  const LEV = new Map(D.levels.map((l) => [l.id, l]));
  const CAT = new Map(D.categories.map((c) => [c.id, c]));
  const CON = new Map(D.concepts.map((c) => [c.id, c]).concat((D.proposed_concepts || []).map((c) => [c.id, { ...c, proposed: true, summary: 'Proposed concept (question bank); not yet in the concept library.', key_points: [], lessons: [], glossary: [] }])));
  const GL = new Map(D.glossary.map((g) => [g.id, g]));
  const Q = D.questions;
  const EX = new Map(D.exams.map((e) => [e.id, e]));
  const PR = new Map(D.practice.map((p) => [p.id, p]));
  const SIT = new Map(D.situations.map((s) => [s.id, s]));
  const PLANS = new Map(D.plans.map((p) => [p.id, p]));
  const R = D.cert_rules;
  const levelName = (id) => (LEV.get(id) || {}).name || 'Level not assigned';
  const tc = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;
  const dur = (s) => (s ? `${Math.round(s / 60)} min` : 'duration unknown');
  const today = () => new Date().toISOString().slice(0, 10);

  /* ================= state + DEMO entitlements ================= */
  const DEMO_USER = { id: 'demo-user-001', name: 'Alex Demo (fictitious)' };
  function entFromPlan(planId) {
    const p = PLANS.get(planId) || PLANS.get('free');
    return p.entitlements.map((e, i) => ({ id: `${planId}-${i}`, ...e, used: 0, source: `plan:${planId}`, granted: today() }));
  }
  const fresh = () => ({ v: 1, user: DEMO_USER, plan: 'free', entitlements: entFromPlan('free'), watched: {}, completed: {},
    checks: {}, practice: {}, attempts: [], demoIgnoreWait: false });
  function load() {
    try { const s = JSON.parse(localStorage.getItem(KEY)); if (s && s.v === 1 && Array.isArray(s.entitlements)) return Object.assign(fresh(), s); } catch (e) { /* corrupt -> fresh */ }
    return fresh();
  }
  let S = load();
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { /* storage full / blocked */ } };
  const hasLearnAll = () => S.entitlements.some((e) => e.product === 'LEARN' && e.scope === 'ALL');
  const canWatch = (l) => l.access === 'FREE_DEMO' || hasLearnAll();
  const freePractice = (p) => hasLearnAll() || (!!p && D.practice.indexOf(p) === 0); // free demo = first practice set
  const attemptEnt = (level) => S.entitlements.find((e) => e.product === 'CERT_ATTEMPT' && (e.level === level || e.level === 'ANY') && e.used < e.attempts);
  const attemptsLeft = (level) => S.entitlements.filter((e) => e.product === 'CERT_ATTEMPT' && (e.level === level || e.level === 'ANY'))
    .reduce((n, e) => n + Math.max(0, e.attempts - e.used), 0);
  const passed = (level) => S.attempts.some((a) => a.level === level && a.passed);
  function examGate(ex) {
    if (!ex.pool.length || ex.n_items < 1) return [false, 'No questions in the bank for this level yet.'];
    if (ex.requires && !passed(ex.requires)) return [false, `Pass the ${levelName(ex.requires)} certification first.`];
    if (passed(ex.level)) return [false, 'Already passed.'];
    const now = Date.now(), hist = S.attempts.filter((a) => a.level === ex.level).map((a) => a.started).sort((x, y) => x - y);
    if (!S.demoIgnoreWait) {
      if (hist.length && now - hist[hist.length - 1] < R.retake_wait_h * 3600e3) return [false, `Retake rule: wait ${R.retake_wait_h} h between attempts.`];
      if (hist.filter((t) => now - t < 30 * 86400e3).length >= R.retake_max_30d) return [false, `Retake rule: max ${R.retake_max_30d} attempts per 30 days.`];
    }
    if (!attemptEnt(ex.level)) return [false, 'You need a certification attempt (DEMO: add one in My account; no payment).'];
    return [true, ''];
  }

  /* ================= seeded randomness (from learnlab-cert) ================= */
  function rng(seed) { let h = 2166136261; for (const c of seed) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } let a = h >>> 0;
    return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function shuffle(arr, r) { const a = arr.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  function makeForm(ex, seed) {
    const r = rng(`${ex.id}:${seed}`);
    const prev = new Set(S.attempts.filter((a) => a.exam === ex.id).flatMap((a) => a.form));
    const srt = ex.pool.slice().sort((a, b) => ((Q[a].difficulty || 3) - (Q[b].difficulty || 3)) || (a < b ? -1 : 1));
    const h = Math.floor(srt.length / 2), easy = shuffle(srt.slice(0, h), r), hard = shuffle(srt.slice(h), r), bal = [];
    for (let i = 0; i < Math.max(easy.length, hard.length); i++) { if (i < hard.length) bal.push(hard[i]); if (i < easy.length) bal.push(easy[i]); }
    const order = bal.filter((q) => !prev.has(q)).concat(bal.filter((q) => prev.has(q)));
    let pick;
    if (ex.levels_from) { // weighted by level (exams.json levels_from), rest filled from the remaining pool
      pick = [];
      for (const [lv, w] of Object.entries(ex.levels_from)) pick.push(...order.filter((q) => Q[q].level === lv).slice(0, Math.round(w * ex.n_items)));
      pick = pick.slice(0, ex.n_items); for (const q of order) { if (pick.length >= ex.n_items) break; if (!pick.includes(q)) pick.push(q); }
    } else pick = order.slice(0, ex.n_items);
    return shuffle(pick, r).map((id) => ({ id, order: shuffle(Q[id].options.map((o, i) => i), r) }));
  }
  function isRight(q, ans) {
    if (ans == null) return false;
    if (q.type === 'multi') { const want = q.options.map((o, i) => (o.correct ? i : -1)).filter((i) => i >= 0).sort().join(); return [...ans].sort().join() === want; }
    if (q.type === 'order') return ans.join() === q.options.map((o, i) => i).join();
    return !!(q.options[ans] && q.options[ans].correct);
  }
  function grade(att) {
    let correct = 0;
    att.form.forEach((f) => { if (isRight(Q[f.id], att.answers[f.id])) correct++; });
    const n = att.form.length, pct = Math.round(1000 * correct / n) / 10, flags = [];
    if (att.seconds / n < R.min_s_per_item) flags.push('TOO_FAST');
    const keys = att.form.map((f) => JSON.stringify(att.answers[f.id]));
    if (n >= 6 && new Set(keys).size === 1) flags.push('SAME_ANSWER_PATTERN');
    const ex = EX.get(att.exam), weak = [];
    if (ex.competency_min_pct) { // per-competency floor (exams.json pass.competency_min_pct), only with enough items
      const by = {}; att.form.forEach((f) => { const c = Q[f.id].competency || '-'; const b = by[c] || (by[c] = [0, 0]); b[1]++; if (isRight(Q[f.id], att.answers[f.id])) b[0]++; });
      for (const [c, [r, k]] of Object.entries(by)) if (k >= (ex.competency_rule_min_items || 3) && 100 * r / k < ex.competency_min_pct) weak.push(c);
    }
    Object.assign(att, { correct, n, pct, pass_pct: ex.pass_pct, flags, weak, passed: pct >= ex.pass_pct && !flags.length && !weak.length });
  }
  function hash(s) { let h = 2166136261; for (const c of s) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return (h >>> 0).toString(36).toUpperCase(); }

  /* ================= helpers ================= */
  const say = (m) => { $('#live').textContent = m; };
  const chips = (l) => `${l.level ? `<span class="chip gold">${esc(l.level)} · ${esc(levelName(l.level))}</span>` : '<span class="chip warn">Level pending</span>'}`
    + `${l.category ? `<span class="chip">${esc(l.category)} · ${esc(CAT.get(l.category).name)}</span>` : ''}`
    + `${l.access === 'FREE_DEMO' ? '<span class="chip gold">Free demo</span>' : (canWatch(l) ? '' : '<span class="chip lock">Members</span>')}`
    + `${l.status !== 'MASTER' ? `<span class="chip warn">${esc(l.status)}</span>` : ''}`;
  const lessonCard = (l) => `<a class="card lesson-item" href="#/lesson/${esc(l.id)}" data-lesson="${esc(l.id)}">
      <span class="thumb" aria-hidden="true">${esc(l.id.slice(5))}</span>
      <span><h3>${esc(l.title)}</h3><span class="small mute">${esc(l.id)} · ${dur(l.duration_s)}${l.pack ? ' · resources' : ''}${(S.completed[l.id]) ? ' · ✓ done' : ''}</span><br>${chips(l)}</span></a>`;
  const empty = (what, why) => `<div class="empty" role="status"><b>${esc(what)}</b><br>${esc(why)}</div>`;
  const srcState = (k) => (D.sources[k] || {}).state;
  const crumbs = (...parts) => `<nav class="crumbs" aria-label="Breadcrumb">${parts.map((p) => (p[1] ? `<a href="${p[1]}">${esc(p[0])}</a>` : esc(p[0]))).join(' / ')}</nav>`;
  function levelPct(level) {
    const ls = D.lessons.filter((l) => l.level === level);
    return ls.length ? Math.round(100 * ls.filter((l) => S.completed[l.id]).length / ls.length) : 0;
  }
  function planBadge() { $('#planBadge').textContent = (PLANS.get(S.plan) || {}).name || 'Free'; }

  /* ================= views ================= */
  function vHome() {
    const nMaster = D.lessons.filter((l) => l.status === 'MASTER').length;
    const free = D.lessons.filter((l) => l.access === 'FREE_DEMO');
    return `<section class="hero"><div class="kicker">E2A Basketball · More than a game</div>
      <h1>Develop your <em>Basketball IQ</em></h1><p>${esc(D.positioning)} Two things only: a structured LEARN library and
      CERTIFICATIONS that check what you understand.</p>
      <div class="row"><a class="btn primary" href="#/learn">Start learning</a><a class="btn" href="#/certifications">See certifications</a></div></section>
      <div class="grid g2">
        <a class="card section-card" href="#/learn" id="secLearn"><div class="big">LEARN</div><p>${nMaster} masterclasses in three levels and seven categories,
          with summaries, court diagrams, drills and glossary.</p><span class="btn ghost">Open the library</span></a>
        <a class="card section-card" href="#/certifications" id="secCert"><div class="big">CERTIFICATIONS</div><p>Foundation, Intermediate and Advanced
          Basketball IQ evaluations, graded automatically. Internal E2A certificates.</p><span class="btn ghost">See the levels</span></a>
      </div>
      <h2 style="margin-top:24px">Choose your <em>level</em></h2>
      <div class="grid g3">${D.levels.map((L) => `<a class="card level-card" href="#/level/${L.id}"><div class="lv">${L.id}</div><h3>${esc(L.name)}</h3>
        <p class="small mute">${esc(L.objective || 'Level objective pending (academy).')}</p>
        <span class="small">${D.lessons.filter((l) => l.level === L.id).length} lessons · ${levelPct(L.id)} % done</span></a>`).join('')}</div>
      <h2 style="margin-top:24px">Free <em>demo</em> lessons</h2>
      ${free.length ? `<div class="grid g3">${free.map(lessonCard).join('')}</div>` : empty('No free demo lessons defined', 'The catalog marks lessons FREE_DEMO; none are marked yet.')}`;
  }

  function vLearn(params) {
    const lv = params.get('level') || '', ca = params.get('cat') || '', q = (params.get('q') || '').trim().toLowerCase(), ac = params.get('access') || '';
    const match = (l) => (!lv || (lv === 'none' ? !l.level : l.level === lv)) && (!ca || l.category === ca) && (!ac || (ac === 'free' ? l.access === 'FREE_DEMO' : canWatch(l)))
      && (!q || [l.title, l.id, l.description, ...(l.concepts || []).map((c) => (CON.get(c) || {}).name || c), ...l.video.chapters.map((c) => c.title),
        ...(l.glossary || []).map((g) => (GL.get(g) || {}).term)].join(' ').toLowerCase().includes(q));
    const list = D.lessons.filter(match).sort((a, b) => (a.level || 'Z').localeCompare(b.level || 'Z') || (a.order ?? 999) - (b.order ?? 999) || a.id.localeCompare(b.id));
    const opt = (v, cur, label) => `<option value="${esc(v)}"${v === cur ? ' selected' : ''}>${esc(label)}</option>`;
    const noLevel = D.lessons.filter((l) => !l.level).length;
    return `${crumbs(['Home', '#/'], ['Learn'])}<h1>Learn</h1>
      <p class="mute">The library: choose a level or a category, then a lesson.${srcState('academy') !== 'loaded' ? ' <span class="chip warn">Levels/categories: provisional mapping (academy.json not loaded)</span>' : ''}</p>
      <div class="grid g3" style="margin-bottom:12px">${D.levels.map((L) => `<a class="card level-card" href="#/level/${L.id}"><div class="lv">${L.id}</div><h3>${esc(L.name)}</h3>
        <span class="small mute">${D.lessons.filter((l) => l.level === L.id).length} lessons</span></a>`).join('')}</div>
      <h2>Categories</h2><nav class="pillnav" aria-label="Categories">${D.categories.map((c) => `<a class="btn ${ca === c.id ? 'primary' : 'ghost'}" href="#/learn?cat=${c.id}">${c.id} · ${esc(c.name)} (${D.lessons.filter((l) => l.category === c.id).length})</a>`).join('')}</nav>
      <form class="filters" id="filters" role="search" onsubmit="return false">
        <div class="q"><label for="fq">Find lessons</label><input id="fq" name="q" type="search" value="${esc(params.get('q') || '')}" placeholder="Title, concept, chapter, term…"></div>
        <div><label for="flv">Level</label><select id="flv" name="level">${opt('', lv, 'All levels')}${D.levels.map((L) => opt(L.id, lv, `${L.id} ${L.name}`)).join('')}${noLevel ? opt('none', lv, `Not assigned (${noLevel})`) : ''}</select></div>
        <div><label for="fca">Category</label><select id="fca" name="cat">${opt('', ca, 'All categories')}${D.categories.map((c) => opt(c.id, ca, `${c.id} ${c.name}`)).join('')}</select></div>
        <div><label for="fac">Access</label><select id="fac" name="access">${opt('', ac, 'All')}${opt('free', ac, 'Free demo')}${opt('mine', ac, 'Available to me')}</select></div>
      </form>
      <p class="small mute" id="count" aria-live="polite">${list.length} lesson${list.length === 1 ? '' : 's'}</p>
      ${list.length ? `<div class="grid g2" id="lessonList">${list.map(lessonCard).join('')}</div>`
        : (D.lessons.length ? empty('No lessons match', 'Change the level, category or search words.') : empty('Library empty', 'No lesson source loaded (catalog / academy / inventory / registry).'))}`;
  }
  function bindLearn() {
    const f = $('#filters'); if (!f) return;
    const go = () => { const p = new URLSearchParams(); for (const [k, v] of new FormData(f)) if (v) p.set(k, v); const h = `#/learn${p.toString() ? '?' + p : ''}`; history.replaceState(null, '', h); render(true); };
    $$('select', f).forEach((s) => s.addEventListener('change', go));
    let t; $('#fq').addEventListener('input', () => { clearTimeout(t); t = setTimeout(go, 200); });
  }

  function vLevel(id) {
    const L = LEV.get(id); if (!L) return vNotFound();
    const ex = D.exams.find((e) => e.level === id);
    const mods = L.modules.length ? L.modules.map((m) => `<section class="card" style="margin-bottom:12px"><h3>${esc(m.name)}${m.fallback ? ' <span class="chip warn">provisional module</span>' : ''}</h3>
        <div class="grid g2">${m.lessons.map((x) => LES.get(x)).filter(Boolean).map(lessonCard).join('')}</div></section>`).join('')
      : empty('No modules yet', 'This level has no lessons mapped yet (academy.json pending).');
    return `${crumbs(['Home', '#/'], ['Learn', '#/learn'], [L.name])}<h1>${esc(L.id)} · ${esc(L.name)}</h1>
      <p>${esc(L.objective || 'Objective pending (academy).')}</p>
      <div class="row"><span class="chip">${levelPct(id)} % of lessons done</span>${L.est_hours ? `<span class="chip">≈ ${esc(L.est_hours)} h</span>` : ''}${L.source === 'fallback' ? '<span class="chip warn">fallback structure (academy.json not loaded)</span>' : ''}
      ${ex ? `<a class="btn" href="#/certifications#${esc(ex.id)}">Final assessment: ${esc(ex.title)}</a>` : ''}</div>
      ${L.competencies.length ? `<h2>Competencies</h2><ul class="clean">${L.competencies.map((c) => `<li><b>${esc(c.name)}</b>: ${esc(c.description)}</li>`).join('')}</ul>` : ''}
      <h2>Modules</h2>${mods}`;
  }

  function vLesson(id, params) {
    const l = LES.get(id); if (!l) return vNotFound();
    const tab = params.get('tab') || 'video';
    const watched = new Set(S.watched[id] || []);
    const locked = !canWatch(l);
    const chs = l.video.chapters;
    const total = l.duration_s || (chs.length ? chs[chs.length - 1].t + 30 : 0);
    const player = locked
      ? `<div class="player" id="player"><span class="label-ph">Members only</span><div class="ph-title">Unlock with a Learn plan</div>
         <div class="ph-sub">This lesson is part of the members library (price TBD, DEMO). Free demo lessons are open to everyone.</div>
         <a class="btn primary" href="#/account">See plans (DEMO)</a>${total ? `<span class="dur">${tc(total)}</span>` : ''}</div>`
      : `<div class="player" id="player" role="img" aria-label="Video placeholder: private master, not hosted yet">
         <span class="label-ph">${l.video.state === 'NOT_RENDERED' ? 'Not rendered yet' : 'Private master: not hosted yet'}</span>
         <div class="ph-title">${esc(l.title)}</div>
         <div class="ph-sub">${l.video.state === 'NOT_RENDERED' ? 'This lesson is planned / candidate: no master exists yet.' : `The ${esc(l.version || '')} master is private and unpublished. No streaming URL exists yet; chapters and duration below are real.`}</div>
         ${total ? `<span class="dur">${tc(total)}</span>` : ''}</div>
         ${total && chs.length ? `<div class="scrub" aria-hidden="true">${chs.map((c) => `<span style="left:${(100 * c.t / total).toFixed(2)}%"></span>`).join('')}</div>` : ''}`;
    const chapterList = chs.length ? `<ol class="chapters" aria-label="Chapters">${chs.map((c, i) => `<li><button type="button" data-ch="${i}" class="${watched.has(i) ? 'done' : ''}" ${locked ? 'disabled' : ''}
        aria-label="Chapter ${i + 1} at ${tc(c.t)}: ${esc(c.title)}${watched.has(i) ? ', watched' : ''}"><span class="tc">${tc(c.t)}</span><span>${esc(c.title)}</span></button></li>`).join('')}</ol>
        <p class="small mute">Clicking a chapter marks it watched (simulated progress: no video is hosted).${l.video.chapters_note ? ' ' + esc(l.video.chapters_note) : ''}</p>`
      : empty('No chapters', 'No chapter card exists for this lesson yet.');
    const tabs = [['video', 'Video'], ['resources', 'Resources'], ['check', 'Check']];
    let body = '';
    if (tab === 'video') {
      body = `${player}<h2 style="margin-top:14px">Chapters</h2>${chapterList}
        <dl class="kv"><dt>Duration</dt><dd>${total ? tc(total) : 'unknown'} <span class="small mute">(${esc(l.provenance.duration_s || 'no source')})</span></dd>
        <dt>Version</dt><dd>${esc(l.version || 'unknown')}</dd><dt>Captions</dt><dd>${l.video.captions ? 'English SRT exists (WebVTT conversion ready, see media plan)' : 'none found'}</dd>
        <dt>Publication</dt><dd>${esc(l.publication_status)} · not owner-approved</dd></dl>
        ${locked ? '' : `<button class="btn ${S.completed[id] ? 'ghost' : 'primary'}" id="markDone" type="button">${S.completed[id] ? '✓ Completed · undo' : 'Mark lesson complete'}</button>`}`;
    } else if (tab === 'resources') {
      if (locked) body = empty('Members resources', 'Summary, diagrams and drills open with a Learn plan (DEMO).');
      else {
        const p = l.pack, s = (p && p.summary) || {};
        const list = (t, a) => (a && a.length ? `<h3>${t}</h3><ul class="clean">${a.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>` : '');
        body = (p ? `<h2>Summary</h2>${list('Principles', s.principles)}${list('Objectives', s.objectives)}${list('Player reads', s.player_reads)}${list('Common mistakes', s.common_mistakes)}
          <h2>Diagrams &amp; drills</h2>${p.drills.map((d, k) => `<section class="card" style="margin-bottom:12px" id="drill${k + 1}"><h3>${esc(d.name)}</h3>
            <p class="small mute">${esc(d.stage)} · ${esc(d.players)} · ${esc(d.space)}</p><div class="drill-svg" role="img" aria-label="Court diagram: ${esc(d.name)}">${d.svg}</div>
            <p><b>Objective.</b> ${esc(d.objective)}</p>${d.organization ? `<p><b>Organization.</b> ${esc(d.organization)}</p>` : ''}${d.development ? `<p><b>Development.</b> ${esc(d.development)}</p>` : ''}
            ${list('Rules', d.rules)}</section>`).join('')}<p class="small mute">Lesson pack status: ${esc(p.status || 'REVIEW_REQUIRED (coach)')}</p>`
          : empty('No lesson pack yet', 'Summary, diagrams and drills exist for 34 lessons; this one is pending.'))
          + `<h2>Glossary</h2>${l.glossary.length ? `<p>${l.glossary.map((g) => `<a class="chip" href="#/glossary/${esc(g)}">${esc(GL.get(g).term)}</a>`).join('')}</p>` : empty('No linked terms', 'No glossary term references this lesson.')}
          <h2>Concepts</h2>${l.concepts.length ? `<p>${l.concepts.map((c) => `<a class="chip" href="#/concept/${esc(c)}">${esc((CON.get(c) || {}).name || c)}</a>`).join('')}</p>` : empty('No concepts linked', 'Concept mapping pending.')}
          ${l.prerequisites.length ? `<h2>Before this lesson</h2><div class="grid g2">${l.prerequisites.map((x) => lessonCard(LES.get(x))).join('')}</div>` : ''}`;
      }
    } else {
      const p = l.pack;
      if (locked) body = empty('Members check', 'The lesson check opens with a Learn plan (DEMO).');
      else if (!p || !p.quiz.length) body = empty('No lesson check yet', 'Quiz items exist for 34 lesson packs; this lesson has none yet.');
      else {
        const res = S.checks[id] || {};
        body = `<h2>Lesson check</h2><p class="small mute">${p.quiz.length} quick reads from this lesson. Not a certification: answers are shown.</p>
          ${p.quiz.map((q, k) => `<div class="q-card" style="margin-bottom:10px" data-q="${k}"><p><b>${k + 1}.</b> ${esc(q.situation)}</p>
            <div class="opts" role="group" aria-label="Options for question ${k + 1}">${q.options.map((o, i) => `<button type="button" class="opt${res[k] !== undefined ? (i === q.answer ? ' right' : (res[k] === i ? ' wrong' : '')) : ''}" data-k="${k}" data-i="${i}" aria-pressed="${res[k] === i}">${esc(o)}</button>`).join('')}</div>
            ${res[k] !== undefined ? `<p class="small">${res[k] === q.answer ? '✓ Correct.' : '✗ Not quite.'} ${esc(q.why)}</p>` : ''}</div>`).join('')}
          <p id="checkScore">${Object.keys(res).length}/${p.quiz.length} answered · ${p.quiz.filter((q, k) => res[k] === q.answer).length} correct</p>`;
      }
      const nq = D.exams.reduce((n, e) => n + e.pool.filter((x) => (Q[x].lessons || []).includes(id)).length, 0);
      body += `<p class="small mute">${nq} certification question${nq === 1 ? '' : 's'} draw on this lesson (not shown here, to keep the evaluations valid). <a href="#/certifications">Certifications</a></p>`;
    }
    return `${crumbs(['Learn', '#/learn'], l.level ? [levelName(l.level), `#/level/${l.level}`] : ['Level pending'], [l.id])}
      <h1>${esc(l.title)}</h1><p>${chips(l)}</p>${l.description ? `<p class="mute">${esc(l.description)}</p>` : ''}
      ${l.objectives.length ? `<p class="small"><b>You will learn to:</b> ${l.objectives.map(esc).join(' · ')}</p>` : ''}
      <div class="tabs" role="tablist" aria-label="Lesson sections">${tabs.map(([k, t]) => `<button role="tab" id="tab-${k}" aria-selected="${k === tab}" aria-controls="panel" tabindex="${k === tab ? 0 : -1}" data-tab="${k}">${t}</button>`).join('')}</div>
      <section id="panel" role="tabpanel" aria-labelledby="tab-${tab}">${body}</section>`;
  }
  function bindLesson(id) {
    $$('[role=tab]').forEach((b, i, all) => {
      b.addEventListener('click', () => { location.hash = `#/lesson/${id}?tab=${b.dataset.tab}`; });
      b.addEventListener('keydown', (e) => {
        const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (!d) return;
        const n = all[(i + d + all.length) % all.length]; n.focus(); location.hash = `#/lesson/${id}?tab=${n.dataset.tab}`;
      });
    });
    $$('[data-ch]').forEach((b) => b.addEventListener('click', () => {
      const w = new Set(S.watched[id] || []); const i = +b.dataset.ch; w.add(i); S.watched[id] = [...w]; save();
      b.classList.add('done'); say(`Chapter ${i + 1} marked as watched`);
      const l = LES.get(id); if (w.size === l.video.chapters.length && !S.completed[id]) { S.completed[id] = today(); save(); say('All chapters watched: lesson complete'); render(true); }
    }));
    const md = $('#markDone'); if (md) md.addEventListener('click', () => { if (S.completed[id]) delete S.completed[id]; else S.completed[id] = today(); save(); render(true); say(S.completed[id] ? 'Lesson complete' : 'Marked not complete'); });
    $$('.opt[data-k]').forEach((b) => b.addEventListener('click', () => {
      const r = S.checks[id] || (S.checks[id] = {}); if (r[b.dataset.k] !== undefined) return; r[b.dataset.k] = +b.dataset.i; save(); render(true, `[data-q="${b.dataset.k}"] .opt`);
    }));
  }

  function vConcept(id) {
    const c = CON.get(id); if (!c) return vNotFound();
    return `${crumbs(['Learn', '#/learn'], ['Concept'])}<h1>${esc(c.name)}</h1><p>${esc(c.summary)}</p>
      ${c.key_points.length ? `<ul class="clean">${c.key_points.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}
      <h2>Lessons</h2>${c.lessons.filter((x) => LES.has(x)).length ? `<div class="grid g2">${c.lessons.filter((x) => LES.has(x)).map((x) => lessonCard(LES.get(x))).join('')}</div>` : empty('No lessons', 'No lesson linked yet.')}
      <h2>Glossary</h2><p>${c.glossary.filter((g) => GL.has(g)).map((g) => `<a class="chip" href="#/glossary/${esc(g)}">${esc(GL.get(g).term)}</a>`).join('') || '<span class="mute">none</span>'}</p>`;
  }
  function vGlossary(id) {
    if (!D.glossary.length) return `${crumbs(['Learn', '#/learn'], ['Glossary'])}<h1>Glossary</h1>${empty('Glossary not loaded', 'glossary.json missing.')}`;
    if (id) {
      const g = GL.get(id); if (!g) return vNotFound();
      return `${crumbs(['Learn', '#/learn'], ['Glossary', '#/glossary'], [g.term])}<h1>${esc(g.term)}</h1><p>${esc(g.definition)}</p>
        ${g.related.length ? `<h2>Related</h2><p>${g.related.map((r) => (GL.has(r) ? `<a class="chip" href="#/glossary/${esc(r)}">${esc(GL.get(r).term)}</a>` : `<a class="chip" href="#/concept/${esc(r)}">${esc((CON.get(r) || {}).name || r)}</a>`)).join('')}</p>` : ''}
        <h2>In lessons</h2>${g.episodes.filter((x) => LES.has(x)).length ? `<div class="grid g2">${g.episodes.filter((x) => LES.has(x)).map((x) => lessonCard(LES.get(x))).join('')}</div>` : empty('No lessons', 'Not linked to a lesson yet.')}`;
    }
    const sorted = D.glossary.slice().sort((a, b) => a.term.localeCompare(b.term));
    return `${crumbs(['Learn', '#/learn'], ['Glossary'])}<h1>Glossary</h1><p class="mute">${sorted.length} terms.</p>
      <div class="grid g3">${sorted.map((g) => `<a class="card" href="#/glossary/${esc(g.id)}"><b>${esc(g.term)}</b><br><span class="small mute">${esc(g.definition.slice(0, 90))}…</span></a>`).join('')}</div>`;
  }

  function vCert() {
    const prac = D.practice;
    return `${crumbs(['Home', '#/'], ['Certifications'])}<h1>Certifications</h1>
      <p>Three automated Basketball IQ evaluations. You pass on what you understand, never on what you pay: a fee buys an
      <b>attempt</b>, not a result.</p><p class="small mute">${esc(R.exams_disclaimer || R.disclaimer) + (R.exams_disclaimer ? " " + esc(R.disclaimer) : "")}</p>
      ${srcState('bank') !== 'loaded' ? `<div class="empty" role="status"><b>Question bank not loaded</b><br>bank.json (assessments agent) is missing: the certification exams have no questions in this build. Practice sets below still work.</div>` : ''}
      ${srcState('exams') !== 'loaded' ? '<p><span class="chip warn">Exam blueprints: fallback rules (exams.json not loaded; owner decision pending)</span></p>' : ''}
      <div class="grid g3">${D.exams.map((e) => {
        const [ok, why] = examGate(e); const best = S.attempts.filter((a) => a.exam === e.id).sort((a, b) => b.pct - a.pct)[0];
        return `<section class="card level-card" id="${esc(e.id)}"><div class="lv">${esc(e.level)}</div><h3>${esc(e.title)}</h3>
          <dl class="kv"><dt>Questions</dt><dd>${e.n_items} (pool ${e.pool.length})</dd><dt>Pass mark</dt><dd>${e.pass_pct} %</dd>
          <dt>Requires</dt><dd>${e.requires ? esc(levelName(e.requires)) + ' certificate' : 'nothing'}</dd>${e.time_limit_min ? `<dt>Time</dt><dd>${e.time_limit_min} min (guide; not enforced in the prototype)</dd>` : ''}${e.competency_min_pct ? `<dt>Floor</dt><dd>${e.competency_min_pct} % in every competency (≥ ${e.competency_rule_min_items} items)</dd>` : ''}
          <dt>Attempts left</dt><dd>${attemptsLeft(e.level)} (DEMO)</dd><dt>Status</dt><dd>${passed(e.level) ? '<b style="color:var(--ok)">PASSED</b>' : best ? `best ${best.pct} %` : 'not attempted'}</dd></dl>
          <p class="small mute">${esc(e.source)}</p>
          ${passed(e.level) ? `<a class="btn primary" href="#/certificate/${esc(S.attempts.find((a) => a.level === e.level && a.passed).id)}">View certificate</a>`
            : `<a class="btn ${ok ? 'primary' : 'ghost'}" href="#/exam/${esc(e.id)}" ${ok ? '' : 'aria-disabled="true"'} data-exam="${esc(e.id)}">Start evaluation</a><p class="small" role="note">${esc(why)}</p>`}</section>`;
      }).join('')}</div>
      <h2 style="margin-top:24px">Practice <em>first</em></h2><p class="small mute">Practice sets show answers and explanations. They never count towards a certificate.</p>
      ${prac.length ? `<div class="grid g3">${prac.map((p, i) => `<a class="card" href="#/practice/${esc(p.id)}"><b>${esc(p.title)}</b><br><span class="small mute">${p.items.length} questions · ${esc(levelName(p.level))}${i === 0 ? ' · free demo' : ''}${(S.practice[p.id] || []).length ? ` · best ${Math.max(...S.practice[p.id])} %` : ''}</span></a>`).join('')}</div>` : empty('No practice sets', 'assessments.json missing.')}
      <h2 style="margin-top:24px">How it works</h2><ol class="clean"><li>Study the level in LEARN.</li><li>Practise until you are ready.</li><li>Start an attempt (one attempt entitlement is used when you start).</li>
      <li>Questions are drawn at random and balanced by difficulty; options are shuffled.</li><li>Pass mark reached and no guessing flags = certificate. Otherwise: feedback and retake after ${R.retake_wait_h} h (max ${R.retake_max_30d} per 30 days).</li></ol>`;
  }

  function vPractice(id, params) {
    const p = PR.get(id); if (!p) return vNotFound();
    if (!freePractice(p)) return `${crumbs(['Certifications', '#/certifications'], [p.title])}<h1>${esc(p.title)}</h1>${empty('Members practice', 'Practice sets beyond the free demo open with a Learn plan (DEMO).')}<p><a class="btn primary" href="#/account">See plans (DEMO)</a></p>`;
    const k = Math.min(+(params.get('i') || 0), p.items.length);
    const st = sessionPractice[id] || (sessionPractice[id] = {});
    if (k >= p.items.length) {
      const c = p.items.filter((it, i) => st[i] === it.answer).length, pct = Math.round(100 * c / p.items.length);
      return `${crumbs(['Certifications', '#/certifications'], [p.title])}<h1>Practice result</h1><p class="verdict ${pct >= p.pass_mark * 100 ? 'ok' : 'no'}">${pct} %</p>
        <p>${c}/${p.items.length} correct. Practice only: no certificate.</p><div class="row"><a class="btn" href="#/practice/${esc(id)}?i=0" id="again">Try again</a><a class="btn primary" href="#/certifications">Back to certifications</a></div>`;
    }
    const it = p.items[k], ans = st[k];
    return `${crumbs(['Certifications', '#/certifications'], [p.title])}<h1>${esc(p.title)}</h1><p class="small mute">Practice · question ${k + 1} of ${p.items.length}</p>
      <div class="meter" aria-hidden="true"><span style="width:${100 * k / p.items.length}%"></span></div>
      <div class="q-card" style="margin-top:12px"><p>${esc(it.situation)}</p><div class="opts" role="group" aria-label="Options">${it.options.map((o, i) => `<button type="button" class="opt${ans !== undefined ? (i === it.answer ? ' right' : ans === i ? ' wrong' : '') : ''}" data-pi="${i}" aria-pressed="${ans === i}">${esc(o)}</button>`).join('')}</div>
      ${ans !== undefined ? `<p>${ans === it.answer ? '✓ Correct.' : '✗ Not quite.'} ${esc(it.why)}${it.source && LES.has(it.source) ? ` <a href="#/lesson/${esc(it.source)}">Review ${esc(it.source)}</a>` : ''}</p><a class="btn primary" id="next" href="#/practice/${esc(id)}?i=${k + 1}">Next</a>` : ''}</div>`;
  }
  const sessionPractice = {};
  function bindPractice(id, params) {
    const k = +(params.get('i') || 0), st = sessionPractice[id] || {};
    $$('[data-pi]').forEach((b) => b.addEventListener('click', () => { if (st[k] !== undefined) return; st[k] = +b.dataset.pi; sessionPractice[id] = st; render(true, '#next'); }));
    if (k === 0 && Object.keys(st).length && !$('[data-pi][aria-pressed="true"]')) { /* restart */ }
    const p = PR.get(id); if (p && k >= p.items.length) {
      const pct = Math.round(100 * p.items.filter((it, i) => st[i] === it.answer).length / p.items.length);
      S.practice[id] = (S.practice[id] || []).concat(pct).slice(-10); save();
      const again = $('#again'); if (again) again.addEventListener('click', () => { delete sessionPractice[id]; });
    }
  }

  /* ---- exam ---- */
  let live = null; // attempt in progress (also persisted)
  function vExam(id) {
    const ex = EX.get(id); if (!ex) return vNotFound();
    const cur = S.attempts.find((a) => a.exam === id && !a.finished);
    if (!cur) {
      const [ok, why] = examGate(ex);
      return `${crumbs(['Certifications', '#/certifications'], [ex.title])}<h1>${esc(ex.title)}</h1>
        <dl class="kv"><dt>Questions</dt><dd>${ex.n_items}, drawn from ${ex.pool.length}</dd><dt>Pass mark</dt><dd>${ex.pass_pct} %</dd>
        <dt>Attempts left</dt><dd>${attemptsLeft(ex.level)} (DEMO)</dd></dl>
        <p class="small mute">Starting uses one attempt. Answer at your own pace: averaging under ${R.min_s_per_item} s per question, or the same answer every time, is not certifiable.</p>
        ${ok ? '<button class="btn primary" id="startExam" type="button">Start attempt</button>' : `<p role="alert"><b>${esc(why)}</b></p><a class="btn" href="#/account">My account (DEMO)</a>`}`;
    }
    live = cur;
    const k = cur.pos, f = cur.form[k], q = Q[f.id];
    const ans = cur.answers[f.id];
    let media = '';
    if (q.media && q.media.svg) media = `<div class="drill-svg" role="img" aria-label="Diagram for this question">${q.media.svg}</div>`;
    else if (q.media && q.media.kind === 'situation') { const s = SIT.get(q.media.ref); media = `<div class="situation-media"><span class="label-ph">Situation</span> <b>${esc(s ? s.title : q.media.ref)}</b><br><span class="small">${esc(s ? s.prompt : '')}</span><br><span class="small mute">Animated situation player: shown as text in this prototype.</span></div>`; }
    let opts;
    if (q.type === 'order') {
      const seq = Array.isArray(ans) ? ans : f.order;
      opts = `<ol class="opts" aria-label="Put in order">${seq.map((oi, j) => `<li class="opt" style="list-style:none">${j + 1}. ${esc(q.options[oi].text)}
        <span class="row" style="float:right"><button type="button" class="btn ghost" data-mv="${j}" data-d="-1" aria-label="Move up" ${j === 0 ? 'disabled' : ''}>↑</button><button type="button" class="btn ghost" data-mv="${j}" data-d="1" aria-label="Move down" ${j === seq.length - 1 ? 'disabled' : ''}>↓</button></span></li>`).join('')}</ol>`;
    } else {
      const sel = q.type === 'multi' ? new Set(ans || []) : new Set(ans == null ? [] : [ans]);
      opts = `<div class="opts" role="group" aria-label="${q.type === 'multi' ? 'Select all that apply' : 'Choose one'}">${f.order.map((oi, j) => `<button type="button" class="opt" data-oi="${oi}" aria-pressed="${sel.has(oi)}">${'ABCDEFG'[j]}. ${esc(q.options[oi].text)}</button>`).join('')}</div>`;
    }
    const answered = q.type === 'order' ? true : (q.type === 'multi' ? (ans || []).length > 0 : ans != null);
    return `${crumbs(['Certifications', '#/certifications'], [ex.title])}<h1>${esc(ex.title)}</h1>
      <p class="small mute">Question ${k + 1} of ${cur.form.length} · attempt ${esc(cur.id)}</p><div class="meter" aria-hidden="true"><span style="width:${100 * k / cur.form.length}%"></span></div>
      <div class="q-card" style="margin-top:12px" data-qid="${esc(q.id)}"><p><b>${esc(q.stem)}</b></p>${q.context ? `<p class="mute">${esc(q.context)}</p>` : ''}${media}${opts}</div>
      <div class="row" style="margin-top:12px">${k > 0 ? '<button class="btn ghost" id="prevQ" type="button">Back</button>' : ''}
      <button class="btn primary" id="nextQ" type="button" ${answered ? '' : 'disabled'}>${k === cur.form.length - 1 ? 'Submit' : 'Next'}</button></div>`;
  }
  function bindExam(id) {
    const ex = EX.get(id); const sb = $('#startExam');
    if (sb) sb.addEventListener('click', () => {
      const ent = attemptEnt(ex.level); if (!ent) return; ent.used++;
      const att = { id: `AT-${hash(id + Date.now() + Math.random())}`, exam: id, level: ex.level, started: Date.now(), pos: 0, answers: {}, finished: false, entitlement: ent.id };
      att.form = makeForm(ex, att.id); S.attempts.push(att); save(); render(true, '.opt');
    });
    if (!live || live.exam !== id || live.finished) return;
    const cur = live, f = cur.form[cur.pos], q = Q[f.id];
    $$('[data-oi]').forEach((b) => b.addEventListener('click', () => {
      const oi = +b.dataset.oi;
      if (q.type === 'multi') { const s = new Set(cur.answers[f.id] || []); s.has(oi) ? s.delete(oi) : s.add(oi); cur.answers[f.id] = [...s]; } else cur.answers[f.id] = oi;
      save(); render(true, `[data-oi="${oi}"]`);
    }));
    $$('[data-mv]').forEach((b) => b.addEventListener('click', () => {
      const seq = (Array.isArray(cur.answers[f.id]) ? cur.answers[f.id] : f.order).slice(), j = +b.dataset.mv, d = +b.dataset.d;
      [seq[j], seq[j + d]] = [seq[j + d], seq[j]]; cur.answers[f.id] = seq; save(); render(true, `[data-mv="${j + d}"]`);
    }));
    const pv = $('#prevQ'); if (pv) pv.addEventListener('click', () => { cur.pos--; save(); render(true); });
    $('#nextQ').addEventListener('click', () => {
      if (q.type === 'order' && !Array.isArray(cur.answers[f.id])) cur.answers[f.id] = f.order.slice();
      if (cur.pos < cur.form.length - 1) { cur.pos++; save(); render(true, '.opt'); return; }
      cur.finished = true; cur.seconds = (Date.now() - cur.started) / 1000; grade(cur); live = null; save(); location.hash = `#/result/${cur.id}`;
    });
  }
  function vResult(id) {
    const a = S.attempts.find((x) => x.id === id && x.finished); if (!a) return vNotFound();
    const ex = EX.get(a.exam);
    const byConcept = {};
    a.form.forEach((f) => (Q[f.id].concepts || ['general']).forEach((c) => { const b = byConcept[c] || (byConcept[c] = [0, 0]); b[1]++; if (isRight(Q[f.id], a.answers[f.id])) b[0]++; }));
    return `${crumbs(['Certifications', '#/certifications'], ['Result'])}<h1>Result</h1>
      <p class="verdict ${a.passed ? 'ok' : 'no'}" id="verdict">${a.passed ? 'Passed' : 'Not passed'}</p>
      <p><b>${a.pct} %</b> (${a.correct}/${a.n}) · pass mark ${a.pass_pct} %${a.flags.length ? ` · <span style="color:var(--err)">${a.flags.join(', ')}: not certifiable</span>` : ''}${(a.weak || []).length ? ` · <span style="color:var(--err)">below the ${ex.competency_min_pct} % floor in: ${a.weak.map((c) => esc(D.competencies[c] || c)).join(', ')}</span>` : ''}</p>
      <div class="meter" aria-hidden="true"><span style="width:${a.pct}%"></span></div>
      <h2>By concept</h2><div class="tablewrap"><table class="t"><thead><tr><th>Concept</th><th>Correct</th></tr></thead><tbody>${Object.entries(byConcept).map(([c, [r, n]]) => `<tr><td>${CON.has(c) ? `<a href="#/concept/${esc(c)}">${esc(CON.get(c).name)}</a>` : esc(c)}</td><td>${r}/${n}</td></tr>`).join('')}</tbody></table></div>
      <h2>Review</h2>${a.form.map((f, i) => { const q = Q[f.id], ok = isRight(q, a.answers[f.id]); return `<details class="card" style="margin-bottom:8px"><summary>${ok ? '✓' : '✗'} ${i + 1}. ${esc(q.stem)}</summary>
        <p class="small">${esc(q.explanation || (q.options.find((o) => o.correct) || {}).why || '')}</p>${(q.lessons || []).filter((x) => LES.has(x)).map((x) => `<a class="chip" href="#/lesson/${esc(x)}">Review ${esc(x)}</a>`).join('')}<p class="small mute">Source: ${esc(q.source || 'n/a')} · ${esc(q.review || '')}</p></details>`; }).join('')}
      <div class="row">${a.passed ? `<a class="btn primary" href="#/certificate/${esc(a.id)}" id="toCert">Get your certificate</a>` : `<a class="btn primary" href="#/learn?level=${esc(a.level)}">Study the level</a>`}<a class="btn ghost" href="#/certifications">Certifications</a></div>`;
  }
  function vCertificate(id) {
    const a = S.attempts.find((x) => x.id === id && x.finished);
    if (!a) return vNotFound();
    if (!a.passed) return `${crumbs(['Certifications', '#/certifications'], ['Certificate'])}<h1>No certificate</h1>${empty('Not passed', 'Certificates are issued only when the pass mark is reached without guessing flags. Paying never changes this.')}`;
    const ex = EX.get(a.exam);
    const certId = `E2A-${a.level}-${hash(a.id + a.pct)}`;
    return `${crumbs(['Certifications', '#/certifications'], ['Certificate'])}<h1 class="sr">Certificate</h1>
      <article class="cert" id="certificate" aria-label="DEMO certificate"><div class="stamp" aria-hidden="true"><span>DEMO – NOT VALID</span></div>
        <p style="letter-spacing:.2em;font-weight:800;color:#A9842F">E2A BASKETBALL · E2A LEARN</p><h2>Certificate of achievement</h2>
        <p>This internal E2A evaluation certifies that</p><p class="name">${esc(S.user.name)}</p>
        <p>passed <b>${esc(ex.title)}</b> (${esc(levelName(a.level))}) with ${a.pct} % (pass mark ${a.pass_pct} %).</p>
        <p class="small">Date ${new Date(a.started).toISOString().slice(0, 10)} · Certificate ${esc(certId)} · Attempt ${esc(a.id)}</p>
        <p class="disc"><b>DEMO – NOT VALID.</b> ${esc(R.disclaimer)} Fictitious learner name; real certificates would be issued and verified server-side.</p></article>
      <div class="row no-print" style="margin-top:12px"><button class="btn" type="button" onclick="window.print()">Print (DEMO)</button><a class="btn ghost" href="#/progress">My progress</a></div>`;
  }

  function vProgress() {
    const done = Object.keys(S.completed).filter((x) => LES.has(x));
    const ch = Object.values(S.watched).reduce((n, a) => n + a.length, 0);
    const fin = S.attempts.filter((a) => a.finished);
    return `${crumbs(['Home', '#/'], ['Progress'])}<h1>Progress</h1>
      <div class="grid g4"><div class="card"><div class="big" style="font-family:var(--display);font-size:36px;color:var(--gold)" id="kLessons">${done.length}</div>lessons completed</div>
      <div class="card"><div style="font-family:var(--display);font-size:36px;color:var(--gold)">${ch}</div>chapters watched</div>
      <div class="card"><div style="font-family:var(--display);font-size:36px;color:var(--gold)">${Object.values(S.practice).flat().length}</div>practice runs</div>
      <div class="card"><div style="font-family:var(--display);font-size:36px;color:var(--gold)" id="kCerts">${fin.filter((a) => a.passed).length}</div>certificates (DEMO)</div></div>
      <h2 style="margin-top:20px">By level</h2>${D.levels.map((L) => `<div style="margin-bottom:10px"><div class="row"><b>${L.id} ${esc(L.name)}</b><span class="small mute">${levelPct(L.id)} % lessons · certification ${passed(L.id) ? 'PASSED' : 'not yet'}</span></div>
        <div class="meter" role="progressbar" aria-label="${esc(L.name)} lessons completed" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${levelPct(L.id)}"><span style="width:${levelPct(L.id)}%"></span></div></div>`).join('')}
      <h2>Evaluation history</h2>${fin.length ? `<div class="tablewrap"><table class="t"><thead><tr><th>Date</th><th>Exam</th><th>Score</th><th>Result</th></tr></thead><tbody>${fin.map((a) => `<tr><td>${new Date(a.started).toISOString().slice(0, 10)}</td><td>${esc(EX.get(a.exam) ? EX.get(a.exam).title : a.exam)}</td><td>${a.pct} %</td><td><a href="#/result/${esc(a.id)}">${a.passed ? 'Passed' : 'Not passed'}</a></td></tr>`).join('')}</tbody></table></div>` : empty('No evaluations yet', 'Your attempts and results will appear here.')}
      <h2>Completed lessons</h2>${done.length ? `<div class="grid g2">${done.map((x) => lessonCard(LES.get(x))).join('')}</div>` : empty('Nothing completed yet', 'Watch chapters or mark a lesson complete.')}`;
  }

  function vAccount() {
    return `${crumbs(['Home', '#/'], ['My account'])}<h1>My account</h1>
      <p><b>${esc(S.user.name)}</b> <span class="chip warn">DEMO user · fictitious</span></p>
      <p class="small mute">Prototype: no sign-in, no payments. Choosing a plan below only changes DEMO entitlements stored in this browser. Prices are owner decisions (TBD).</p>
      <h2>Plans (proposal, prices TBD)</h2><div class="grid g4">${D.plans.map((p) => `<section class="card plan" aria-current="${S.plan === p.id}"><h3>${esc(p.name)}</h3><div class="price">${esc(p.price)}</div>
        <ul class="clean small">${p.entitlements.map((e) => `<li>${esc(e.product)}${e.scope ? ' · ' + esc(e.scope) : ''}${e.level ? ' · level ' + esc(e.level) : ''}${e.attempts ? ` · ${e.attempts} attempt` : ''}</li>`).join('')}</ul>
        ${p.id === 'cert_pack' ? `<button class="btn" type="button" data-addpack="1">Add DEMO attempt</button>` : `<button class="btn ${S.plan === p.id ? 'ghost' : 'primary'}" type="button" data-plan="${esc(p.id)}">${S.plan === p.id ? 'Current (DEMO)' : 'Switch (DEMO)'}</button>`}</section>`).join('')}</div>
      <h2 style="margin-top:20px">Entitlements (user → entitlements)</h2><div class="tablewrap"><table class="t" id="entTable"><thead><tr><th>Product</th><th>Scope / level</th><th>Attempts</th><th>Source</th></tr></thead><tbody>
        ${S.entitlements.map((e) => `<tr><td>${esc(e.product)}</td><td>${esc(e.scope || e.level || '')}</td><td>${e.attempts ? `${e.attempts - e.used}/${e.attempts}` : '—'}</td><td>${esc(e.source)}</td></tr>`).join('')}</tbody></table></div>
      <h2>Demo controls</h2><label class="row"><input type="checkbox" id="ignWait" ${S.demoIgnoreWait ? 'checked' : ''}> Ignore the ${R.retake_wait_h} h retake wait (testing only)</label>
      <div class="row" style="margin-top:8px"><button class="btn ghost" id="reset" type="button">Reset demo data</button></div>
      <h2 style="margin-top:20px">Data sources of this build</h2><div class="tablewrap"><table class="t" id="sources"><thead><tr><th>Source</th><th>State</th><th>Items</th><th>Note</th></tr></thead><tbody>
        ${Object.entries(D.sources).map(([k, s]) => `<tr><td>${esc(k)}</td><td>${s.state === 'loaded' ? 'loaded' : `<span class="chip warn">${esc(s.state)}</span>`}</td><td>${s.count ?? '—'}</td><td class="small">${esc(s.note)}</td></tr>`).join('')}</tbody></table></div>
      <p class="small mute">Built ${esc(D.built)} · schema ${esc(D.schema)}</p>`;
  }
  function bindAccount() {
    $$('[data-plan]').forEach((b) => b.addEventListener('click', () => {
      const keep = S.entitlements.filter((e) => e.source === 'demo:attempt-pack' || (e.product === 'CERT_ATTEMPT' && e.used > 0));
      S.plan = b.dataset.plan; S.entitlements = entFromPlan(S.plan).concat(keep); save(); planBadge(); render(true); say(`Demo plan: ${PLANS.get(S.plan).name}`);
    }));
    $$('[data-addpack]').forEach((b) => b.addEventListener('click', () => {
      S.entitlements.push({ id: `pack-${Date.now()}`, product: 'CERT_ATTEMPT', level: 'ANY', attempts: 1, used: 0, source: 'demo:attempt-pack', granted: today() });
      save(); render(true); say('DEMO attempt added (no payment)');
    }));
    $('#ignWait').addEventListener('change', (e) => { S.demoIgnoreWait = e.target.checked; save(); });
    $('#reset').addEventListener('click', () => { S = fresh(); save(); planBadge(); render(true); say('Demo data reset'); });
  }
  function vNotFound() { return `<h1>Not found</h1><p>This page does not exist.</p><a class="btn" href="#/">Home</a>`; }

  /* ================= router ================= */
  function route() {
    const h = location.hash.replace(/^#/, '') || '/';
    const [path, qs] = h.split('?');
    const parts = path.split('/').filter(Boolean).map(decodeURIComponent);
    return { parts, params: new URLSearchParams(qs || '') };
  }
  function render(keepFocus, focusSel) {
    const { parts, params } = route();
    const [a, b] = parts; let html, sec = 'home', bind = null;
    switch (a) {
      case undefined: html = vHome(); break;
      case 'learn': html = vLearn(params); sec = 'learn'; bind = bindLearn; break;
      case 'level': html = vLevel(b); sec = 'learn'; break;
      case 'lesson': html = vLesson(b, params); sec = 'learn'; bind = () => bindLesson(b); break;
      case 'concept': html = vConcept(b); sec = 'learn'; break;
      case 'glossary': html = vGlossary(b); sec = 'learn'; break;
      case 'certifications': html = vCert(); sec = 'cert'; break;
      case 'practice': html = vPractice(b, params); sec = 'cert'; bind = () => bindPractice(b, params); break;
      case 'exam': html = vExam(b); sec = 'cert'; bind = () => bindExam(b); break;
      case 'result': html = vResult(b); sec = 'cert'; break;
      case 'certificate': html = vCertificate(b); sec = 'cert'; break;
      case 'progress': html = vProgress(); sec = 'progress'; break;
      case 'account': html = vAccount(); sec = 'account'; bind = bindAccount; break;
      default: html = vNotFound();
    }
    const fid = keepFocus && document.activeElement && document.activeElement.id;
    main.innerHTML = html;
    $$('[data-sec]').forEach((x) => { if (x.dataset.sec === sec) x.setAttribute('aria-current', 'page'); else x.removeAttribute('aria-current'); });
    if (bind) bind();
    const h1 = $('h1', main); document.title = `${h1 ? h1.textContent.trim() : 'E2A Learn'} · E2A Learn`;
    if (keepFocus) { const el = (fid && document.getElementById(fid)) || (focusSel && $(focusSel, main)); if (el) el.focus(); }
    else { if (h1) { h1.setAttribute('tabindex', '-1'); h1.focus({ preventScroll: true }); } window.scrollTo(0, 0); }
  }
  window.addEventListener('hashchange', () => render(false));
  $('.skip').addEventListener('click', (e) => { e.preventDefault(); main.focus(); }); // hash routing: do not navigate to #main
  planBadge();
  render(true); // first paint: keep the natural focus order (skip link first)
  // test hook (DEMO only): lets the UI suite age an attempt so anti-guessing timing can be exercised quickly
  window.__site = { data: D, state: () => S, ageLive: (sec) => { if (live) { live.started -= sec * 1000; save(); } }, Q, isRight };
})();
