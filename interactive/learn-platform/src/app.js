/* E2A Learn platform V004 — single-file offline app. Data is embedded by build.py; state lives in localStorage. */
(() => {
  'use strict';
  const DOC = JSON.parse(document.getElementById('data').textContent);
  const KEY = 'e2a_learn_platform_v2', OLD_KEY = 'e2a_learn_platform_v1';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const EP = new Map(DOC.episodes.map((e) => [e.id, e]));
  const CON = new Map(DOC.concepts.map((c) => [c.id, c]));
  const GL = new Map(DOC.glossary.map((t) => [t.id, t]));
  const AS = new Map(DOC.assessments.map((a) => [a.id, a]));
  const PA = new Map(DOC.paths.map((p) => [p.id, p]));
  const LESSONS = DOC.episodes.filter((e) => e.lesson);
  const LV = DOC.levels;
  const SRC = DOC.sources;
  const CONTENT_DIR = 'docs/e2a-learn/content/';
  const main = $('#main');
  const ICON = {
    heart: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 017-2.6A4 4 0 0119 10c0 5.6-7 10-7 10z"/></svg>',
    ext: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 01-1 1H5a1 1 0 01-1-1V7a1 1 0 011-1h5"/></svg>',
    play: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>',
    spark: '<svg viewBox="0 0 24 24" aria-hidden="true" width="14" height="14"><path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5L18 18M6 18l2.5-2.5M15.5 8.5L18 6"/></svg>',
  };

  /* ================= state ================= */
  const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
  const fresh = () => ({ v: 2, chapters: {}, quiz: {}, assess: {}, fav: [], history: [], days: [], created: today() });
  function normalize(s) {
    const f = fresh();
    for (const k of Object.keys(f)) if (s[k] === undefined || typeof s[k] !== typeof f[k] || Array.isArray(f[k]) !== Array.isArray(s[k])) s[k] = f[k];
    s.v = 2; return s;
  }
  function loadState() {
    try { const s = JSON.parse(localStorage.getItem(KEY)); if (s && s.v === 2) return normalize(s); } catch (e) { /* corrupt -> fresh */ }
    const s = fresh();
    try { // migrate the V01 prototype store {EPID:{ch:[i],quiz:{qi:choice}}}
      const old = JSON.parse(localStorage.getItem(OLD_KEY));
      if (old && typeof old === 'object') for (const [id, p] of Object.entries(old)) {
        if (!EP.has(id) || !p) continue;
        if (Array.isArray(p.ch) && p.ch.length) s.chapters[id] = p.ch.filter(Number.isInteger);
        if (p.quiz && Object.keys(p.quiz).length) s.quiz[id] = p.quiz;
      }
    } catch (e) { /* ignore */ }
    return s;
  }
  let S = loadState();
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { toast('Could not save: browser storage is full or blocked'); } };
  const activity = () => { const d = today(); if (!S.days.includes(d)) S.days.push(d); };
  function visit(kind, id) {
    const h = S.history;
    if (h[0] && h[0].k === kind && h[0].id === id) h[0].t = new Date().toISOString();
    else h.unshift({ k: kind, id, t: new Date().toISOString() });
    if (h.length > 200) h.length = 200;
    save();
  }
  const isFav = (key) => S.fav.includes(key);
  function toggleFav(key) {
    const i = S.fav.indexOf(key);
    if (i >= 0) S.fav.splice(i, 1); else S.fav.unshift(key);
    save(); return i < 0;
  }

  /* ================= progress model ================= */
  const watched = (e) => (S.chapters[e.id] || []).filter((i) => i < e.chapters.length);
  const answers = (e) => S.quiz[e.id] || {};
  function lessonPct(e) {
    const total = e.chapters.length + (e.lesson ? e.lesson.quiz.length : 0);
    if (!total) return 0;
    const done = watched(e).length + (e.lesson ? Object.keys(answers(e)).filter((k) => +k < e.lesson.quiz.length).length : 0);
    return Math.round((100 * done) / total);
  }
  const started = (e) => lessonPct(e) > 0;
  const completed = (e) => lessonPct(e) === 100;
  function quizScore(e) {
    if (!e.lesson) return { right: 0, done: 0 };
    const a = answers(e); let right = 0, done = 0;
    e.lesson.quiz.forEach((q, i) => { if (a[i] !== undefined) { done++; if (+a[i] === q.answer) right++; } });
    return { right, done };
  }
  const bestAttempt = (id) => { const r = S.assess[id]; return r && r.best; };
  const passed = (a) => { const b = bestAttempt(a.id); return !!b && b.score >= a.pass_mark; };
  function conceptLessons(c) {
    const s = new Set(c.lessons);
    LESSONS.forEach((e) => { if ((e.lesson.concepts || []).includes(c.id)) s.add(e.id); });
    return [...s].filter((id) => EP.has(id));
  }
  const conceptEpisodes = (c) => [...new Set([...c.episodes, ...conceptLessons(c)])].filter((id) => EP.has(id)).sort();
  const conceptAssessments = (c) => DOC.assessments.filter((a) => a.concepts.includes(c.id));
  function mastery(c) {
    let right = 0, done = 0;
    conceptLessons(c).forEach((id) => { const q = quizScore(EP.get(id)); right += q.right; done += q.done; });
    conceptAssessments(c).forEach((a) => { const b = bestAttempt(a.id); if (b) { right += b.right; done += b.total; } });
    return { right, done, pct: done ? Math.round((100 * right) / done) : null };
  }
  function stepDone(st) {
    if (st.lesson) return EP.has(st.lesson) && completed(EP.get(st.lesson));
    if (st.assessment) return AS.has(st.assessment) && passed(AS.get(st.assessment));
    return false;
  }
  function streak() {
    const days = [...new Set(S.days)].sort();
    const set = new Set(days);
    const key = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    let cur = 0; const d = new Date();
    if (!set.has(key(d))) d.setDate(d.getDate() - 1);
    while (set.has(key(d))) { cur++; d.setDate(d.getDate() - 1); }
    let best = 0, run = 0, prev = null;
    for (const s of days) {
      const t = new Date(s + 'T12:00:00');
      run = prev && Math.round((t - prev) / 864e5) === 1 ? run + 1 : 1;
      best = Math.max(best, run); prev = t;
    }
    return { cur, best, total: days.length };
  }

  /* ================= recommendations (rule-based, each with a reason) ================= */
  function recommendations(limit = 6) {
    const out = [], seen = new Set();
    const add = (type, id, why) => { const k = type + ':' + id; if (seen.has(k) || out.length >= limit) return; seen.add(k); out.push({ type, id, why }); };
    const lastLessons = S.history.filter((h) => h.k === 'lesson' && EP.has(h.id)).map((h) => EP.get(h.id));
    // 1. continue what you started
    lastLessons.filter((e) => started(e) && !completed(e)).forEach((e) => add('lesson', e.id, `Continue: ${lessonPct(e)}% done (${watched(e).length}/${e.chapters.length} chapters)`));
    // 2. missing prerequisites of lessons you are working on
    DOC.episodes.filter((e) => e.lesson && started(e)).forEach((e) => e.lesson.prereq_ids.forEach((p) => {
      if (!completed(EP.get(p))) add('lesson', p, `Prerequisite of ${e.id} ${e.title}`);
    }));
    // 3. concept gaps
    DOC.concepts.map((c) => ({ c, m: mastery(c) })).filter((x) => x.m.done >= 2 && x.m.pct < 60).sort((a, b) => a.m.pct - b.m.pct).forEach(({ c, m }) => {
      const l = conceptLessons(c).map((id) => EP.get(id)).find((e) => !completed(e));
      if (l) add('lesson', l.id, `Concept gap: ${m.pct}% on “${c.name}”`);
      const a = conceptAssessments(c).find((x) => !passed(x));
      if (a) add('assessment', a.id, `Re-test “${c.name}” (${m.pct}% so far)`);
    });
    // 4. next step of a path you started
    DOC.paths.forEach((p) => {
      const done = p.steps.filter(stepDone).length;
      if (!done) return;
      const nx = p.steps.find((st) => !stepDone(st));
      if (nx) add(nx.lesson ? 'lesson' : 'assessment', nx.lesson || nx.assessment, `Next step in “${p.name}” (${done}/${p.steps.length})`);
    });
    // 5. check understanding after finished lessons
    DOC.episodes.filter((e) => e.lesson && completed(e)).forEach((e) => (e.lesson.concepts || []).forEach((cid) => {
      DOC.assessments.filter((a) => a.concepts.includes(cid) && !bestAttempt(a.id)).forEach((a) => add('assessment', a.id, `Check what you learned in ${e.id}`));
    }));
    // 6. same theme as your last lesson
    if (lastLessons[0]) DOC.episodes.filter((e) => e.theme === lastLessons[0].theme && e.lesson && !started(e)).forEach((e) => add('lesson', e.id, `Same theme as ${lastLessons[0].id}: ${e.theme}`));
    // 7. cold start: full lesson packs, easiest level first, prerequisites already met
    LESSONS.filter((e) => !started(e)).sort((a, b) => LV.indexOf(a.lesson.level) - LV.indexOf(b.lesson.level) || a.n - b.n)
      .forEach((e) => {
        const pre = e.lesson.prereq_ids.filter((p) => !completed(EP.get(p)));
        add('lesson', e.id, pre.length ? `${e.lesson.level} · full lesson pack (watch ${pre.join(', ')} first)` : `${e.lesson.level} level · full lesson pack, no prerequisites pending`);
      });
    return out;
  }

  /* ================= search ================= */
  const norm = (s) => String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  const toks = (s) => norm(s).split(/[^a-z0-9]+/).filter(Boolean);
  const KIND_LABEL = { lesson: 'Lesson', chapter: 'Chapter', concept: 'Concept', term: 'Glossary', drill: 'Drill', assessment: 'Assessment', path: 'Path', iq: 'IQ' };
  const KIND_BOOST = { lesson: 1.25, concept: 1.15, term: 1.1, drill: 1, chapter: .9, assessment: 1, path: 1, iq: .9 };
  let INDEX = null;
  function buildIndex() {
    const D = [];
    const push = (kind, id, title, sub, href, fields) => D.push({ kind, id, title, sub, href, fields: fields.map(([t, w]) => ({ t: toks(t), raw: norm(t), w })) });
    DOC.episodes.forEach((e) => {
      const l = e.lesson;
      const body = l ? [...Object.values(l.summary || {}).flat(), l.category].join(' ') : '';
      const cn = l ? (l.concepts || []).map((c) => CON.get(c)?.name).join(' ') : '';
      push('lesson', e.id, e.title, `${e.id} · ${e.theme}${l ? ' · ' + l.level : ''}`, `#/lesson/${e.id}`,
        [[e.title, 10], [e.id + ' ' + e.n, 6], [e.theme, 3], [e.chapters.map((c) => c.title).join(' '), 2], [cn, 4], [body, 1]]);
      e.chapters.forEach((c, i) => push('chapter', `${e.id}#${i}`, c.title.toLowerCase(), `${e.id} · ${c.tc} · ${e.title}`, `#/lesson/${e.id}?ch=${i}`, [[c.title, 7]]));
      if (l) l.drills.forEach((d, k) => push('drill', `${e.id}/${k + 1}`, d.name, `${e.id} · ${d.stage} · ${d.space}`, `#/drill/${e.id}/${k + 1}`,
        [[d.name, 10], [d.objective, 2], [d.stage + ' ' + d.players + ' ' + d.space, 1.5], [[d.organization, d.development].flat().join(' '), 1]]));
    });
    DOC.concepts.forEach((c) => push('concept', c.id, c.name, `${c.category || 'Concept'} · ${c.level}`, `#/concept/${c.id}`, [[c.name, 10], [c.category, 3], [c.summary, 2], [(c.key_points || []).join(' '), 1]]));
    DOC.glossary.forEach((t) => push('term', t.id, t.term, t.definition.slice(0, 90), `#/glossary/${t.id}`, [[t.term, 10], [t.definition, 2]]));
    DOC.assessments.forEach((a) => push('assessment', a.id, a.title, `${a.items.length} questions · pass ${Math.round(a.pass_mark * 100)}%`, `#/assessment/${a.id}`, [[a.title, 10], [a.concepts.map((c) => CON.get(c)?.name).join(' '), 3]]));
    DOC.paths.forEach((p) => push('path', p.id, p.name, `${p.steps.length} steps · ${p.audience || ''}`, `#/path/${p.id}`, [[p.name, 10], [p.description, 2]]));
    DOC.iq.forEach((q) => push('iq', q.id, q.situation, `${q.episode} · Level ${q.level} · ${q.mode}`, `#/iq?focus=${q.id}`, [[q.situation, 8], [q.prompt, 2], [q.mode, 1]]));
    return D;
  }
  function search(q) {
    INDEX = INDEX || buildIndex();
    const qt = toks(q); if (!qt.length) return [];
    const phrase = norm(q).trim();
    const res = [];
    for (const d of INDEX) {
      let score = 0, ok = true;
      for (const t of qt) {
        let best = 0;
        for (const f of d.fields) {
          if (!f.t.length) continue;
          let m = 0;
          for (const ft of f.t) { if (ft === t) { m = 1; break; } if (ft.startsWith(t)) m = Math.max(m, t.length > 1 ? .65 : .2); else if (t.length > 2 && ft.includes(t)) m = Math.max(m, .3); }
          best = Math.max(best, m * f.w);
        }
        if (!best) { ok = false; break; }
        score += best;
      }
      if (!ok) continue;
      if (qt.length > 1 && d.fields[0].raw.includes(phrase)) score += d.fields[0].w * 1.5;
      if (d.fields[0].raw === phrase) score += 10;
      res.push({ d, score: score * KIND_BOOST[d.kind] });
    }
    return res.sort((a, b) => b.score - a.score || a.d.title.localeCompare(b.d.title)).map((r) => r.d);
  }
  function hl(text, q) {
    const qt = toks(q).filter((t) => t.length > 0);
    if (!qt.length) return esc(text);
    const re = new RegExp('(' + qt.map((t) => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|') + ')', 'ig');
    return String(text).split(re).map((p, i) => (i % 2 ? `<mark>${esc(p)}</mark>` : esc(p))).join('');
  }

  /* ================= small UI helpers ================= */
  function toast(msg) {
    const t = $('#toast'); t.textContent = msg; t.hidden = false;
    clearTimeout(toast.h); toast.h = setTimeout(() => { t.hidden = true; }, 2400);
  }
  const announce = (msg) => { const l = $('#live'); l.textContent = ''; setTimeout(() => { l.textContent = msg; }, 30); };
  const plural = (n, w, p) => `${n} ${n === 1 ? w : (p || w + 's')}`;
  const status = (s) => `<span class="chip review" title="Content status">${esc(s || 'REVIEW_REQUIRED (coach)')}</span>`;
  const favBtn = (key, label) => `<button class="fav" type="button" data-fav="${esc(key)}" aria-pressed="${isFav(key)}" aria-label="${isFav(key) ? 'Remove from' : 'Add to'} favourites: ${esc(label)}" title="Favourite">${ICON.heart}</button>`;
  const emptyBox = (title, text, actions = '') => `<div class="empty" role="note"><h3>${esc(title)}</h3><p>${text}</p>${actions ? `<div class="btn-row">${actions}</div>` : ''}</div>`;
  const missing = (file, what) => emptyBox(`No ${what} in this build yet`, `This view is ready, but <code>${esc(CONTENT_DIR + file)}</code> was not found when the platform was built. It appears automatically when the content team adds it and the platform is rebuilt.`);
  const levelChip = (l) => (l ? `<span class="chip gold">${esc(l)}</span>` : '');
  const list = (arr) => (arr && arr.length ? `<ul class="clean">${arr.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>` : '<p class="muted small">Not in the lesson pack.</p>');
  const lessonLink = (id) => (EP.has(id) ? `<a href="#/lesson/${id}">${id} · ${esc(EP.get(id).title)}</a>` : esc(id));
  const head = (eyebrow, title, lede = '', right = '') => `<div class="page-head"><div class="sec-head" style="margin:0"><div><p class="eyebrow">${esc(eyebrow)}</p><h1 tabindex="-1">${title}</h1></div>${right}</div>${lede ? `<p class="lede">${lede}</p>` : ''}</div>`;

  const THEME_GLYPH = { // tiny original court diagrams per theme (no frames from masters)
    'Attacking zones': [[50, 30, 'x'], [80, 30, 'x'], [110, 30, 'x'], [62, 52, 'x'], [98, 52, 'x'], [80, 68, 'o']],
    'Zone & combination defense': [[60, 34, 'x'], [100, 34, 'x'], [50, 58, 'x'], [80, 50, 'x'], [110, 58, 'x']],
    'Press & traps': [[64, 40, 'x'], [86, 40, 'x'], [75, 52, 'o'], [40, 66, 'x'], [118, 66, 'x']],
    'Press break': [[30, 62, 'o'], [75, 46, 'o'], [120, 62, 'o'], [75, 72, 'o']],
    'Man-to-man defense': [[50, 46, 'o'], [56, 52, 'x'], [104, 46, 'o'], [98, 52, 'x'], [80, 66, 'o'], [80, 58, 'x']],
    'Pick and roll & handoffs': [[76, 64, 'o'], [86, 56, 'o'], [72, 56, 'x']],
    'Offense: actions & principles': [[40, 34, 'o'], [120, 34, 'o'], [56, 64, 'o'], [104, 64, 'o'], [80, 74, 'o']],
  };
  function courtSvg(theme) {
    const g = (THEME_GLYPH[theme] || []).map(([x, y, k]) => k === 'x'
      ? `<path d="M${x - 4} ${y - 4}l8 8M${x + 4} ${y - 4}l-8 8" stroke="#fff" stroke-width="2"/>`
      : `<circle cx="${x}" cy="${y}" r="4.5" fill="#C9A24D" stroke="none"/>`).join('');
    return `<svg class="court" viewBox="0 0 160 90" aria-hidden="true" preserveAspectRatio="xMidYMid slice"><g stroke="currentColor" stroke-width="1" opacity=".55"><path d="M10 6h140v84"/><path d="M10 6v84"/><rect x="58" y="6" width="44" height="38"/><circle cx="80" cy="44" r="12"/><path d="M22 6v20a58 58 0 00116 0V6"/><circle cx="80" cy="14" r="3"/></g>${g}</svg>`;
  }
  function epCard(e, why = '') {
    const p = lessonPct(e), l = e.lesson;
    return `<a class="card" href="#/lesson/${e.id}" data-id="${e.id}">
      <div class="thumb">${courtSvg(e.theme)}<span class="num">${String(e.n).padStart(2, '0')}</span><span class="dur">${esc(e.duration.split('.')[0])}</span>${l ? '<span class="pack">LESSON PACK</span>' : ''}</div>
      ${p ? `<div class="pbar" role="img" aria-label="${p}% complete"><i style="width:${p}%"></i></div>` : ''}
      <div class="body">
        <span class="id"><span>${e.id}</span><span>· ${plural(e.chapters.length, 'chapter')}</span></span>
        <span class="t">${esc(e.title)}</span>
        ${why ? `<span class="why">${ICON.spark}<span>${esc(why)}</span></span>` : ''}
        <span class="chips"><span class="chip">${esc(e.theme)}</span>${l ? levelChip(l.level) : ''}${e.iq_n ? `<span class="chip ok">IQ ×${e.iq_n}</span>` : ''}${completed(e) ? '<span class="chip ok">Completed</span>' : ''}</span>
      </div></a>`;
  }
  DOC.episodes.forEach((e) => { e.iq_n = DOC.iq.filter((q) => q.episode === e.id).length; });
  function asCard(a, why = '') {
    const b = bestAttempt(a.id);
    return `<a class="card" href="#/assessment/${a.id}"><div class="body">
      <span class="id">${esc(a.id)} · ${plural(a.items.length, 'question')} · pass mark ${Math.round(a.pass_mark * 100)}%</span>
      <span class="t">${esc(a.title)}</span>${why ? `<span class="why">${ICON.spark}<span>${esc(why)}</span></span>` : ''}
      <span class="chips">${levelChip(a.level)}${a.concepts.map((c) => `<span class="chip">${esc(CON.get(c)?.name || c)}</span>`).join('')}
      ${b ? (passed(a) ? `<span class="chip ok">Passed · best ${Math.round(b.score * 100)}%</span>` : `<span class="chip warn">Best ${Math.round(b.score * 100)}%</span>`) : '<span class="chip">Not taken</span>'}</span>
    </div></a>`;
  }
  const recCard = (r) => (r.type === 'lesson' ? epCard(EP.get(r.id), r.why) : asCard(AS.get(r.id), r.why));
  function pathCard(p) {
    const done = p.steps.filter(stepDone).length, pct = p.steps.length ? Math.round((100 * done) / p.steps.length) : 0;
    return `<a class="card path-card" href="#/path/${p.id}"><div class="body">
      <span class="id">${esc(p.audience === 'coaches' ? 'For coaches' : 'For players')}${p.position && p.position !== 'all' ? ' · ' + esc(p.position) : ''}${p.age ? ' · ' + esc(p.age) : ''}</span>
      <span class="t">${esc(p.name)}</span>
      <span class="muted small">${esc(p.description || '')}</span>
      <span class="chips"><span class="chip gold">${plural(p.steps.length, 'step')}</span><span class="chip">${done}/${p.steps.length} done</span>${p.source !== 'paths.json' ? '<span class="chip review">Auto path</span>' : ''}</span>
    </div><div class="pbar" role="img" aria-label="${pct}% of the path done"><i style="width:${pct}%"></i></div></a>`;
  }

  /* ================= views ================= */
  const V = {};

  V.home = () => {
    const rec = recommendations(6);
    const cont = S.history.filter((h) => h.k === 'lesson' && EP.has(h.id)).map((h) => EP.get(h.id)).filter((e, i, a) => started(e) && !completed(e) && a.indexOf(e) === i).slice(0, 8);
    const st = streak();
    const iqLv = [1, 2, 3].map((l) => DOC.iq.filter((q) => q.level === l).length);
    return `
    <section class="hero" aria-labelledby="hero-h">
      <svg class="hero-court" viewBox="0 0 300 200" aria-hidden="true"><path d="M10 10h280v190M10 10v190"/><rect x="105" y="10" width="90" height="80"/><circle cx="150" cy="90" r="26"/><path d="M30 10v40a120 120 0 00240 0V10"/><circle cx="150" cy="26" r="6"/></svg>
      <p class="eyebrow">E2A Learn · European basketball</p>
      <h1 id="hero-h" tabindex="-1">Read the game. <em>Play smarter.</em></h1>
      <p class="lede">${DOC.episodes.length} tactical masterclasses with real chapter timecodes, lesson packs with drills and quizzes, learning paths, assessments and Basketball IQ reads. MORE THAN A GAME.</p>
      <div class="btn-row">${cont[0] ? `<a class="btn" href="#/lesson/${cont[0].id}">${ICON.play} Continue ${cont[0].id}</a>` : `<a class="btn" href="#/lesson/${rec[0] ? rec[0].id : DOC.episodes[0].id}">${ICON.play} Start learning</a>`}<a class="btn ghost" href="#/catalog">Browse all ${DOC.episodes.length}</a></div>
      <div class="hero-stats">
        <div><b>${DOC.episodes.length}</b><span>Masterclasses</span></div>
        <div><b>${SRC.chapters}</b><span>Chapters</span></div>
        <div><b>${SRC.lessons}</b><span>Lesson packs</span></div>
        <div><b>${SRC.iq}</b><span>IQ reads</span></div>
        <div><b>${st.cur}</b><span>Day streak</span></div>
      </div>
    </section>
    <section class="sec" aria-labelledby="cont-h"><div class="sec-head"><h2 id="cont-h">Continue learning</h2><a href="#/history">History</a></div>
      ${cont.length ? `<div class="rail">${cont.map((e) => epCard(e, `${lessonPct(e)}% done`)).join('')}</div>` : emptyBox('Nothing in progress yet', 'Open any masterclass and tick a chapter or answer a question: it will show up here.')}</section>
    <section class="sec" aria-labelledby="rec-h"><div class="sec-head"><h2 id="rec-h">Recommended for you</h2><a href="#/progress">Why these?</a></div>
      ${rec.length ? `<div class="rail">${rec.map(recCard).join('')}</div>` : emptyBox('No recommendations', 'Recommendations need lesson packs; none are in this build.')}</section>
    <section class="sec" aria-labelledby="fp-h"><div class="sec-head"><h2 id="fp-h">Featured learning paths</h2><a href="#/paths">All paths</a></div>
      ${DOC.paths.length ? `<div class="grid wide">${DOC.paths.slice(0, 3).map(pathCard).join('')}</div>` : emptyBox('No learning paths yet', 'Paths appear when paths.json or lesson packs with audiences exist.')}</section>
    <section class="sec" aria-labelledby="iq-h"><div class="panel" style="display:grid;gap:14px;grid-template-columns:minmax(0,1fr) auto;align-items:center">
      <div><p class="eyebrow">Basketball IQ</p><h2 id="iq-h">Make the read before the play happens</h2>
      <p class="muted">${DOC.iq.length ? `${DOC.iq.length} decision scenarios built from the real plays of the masterclasses: ${iqLv[0]} level 1, ${iqLv[1]} level 2, ${iqLv[2]} level 3.` : 'No IQ scenarios in this build.'}</p></div>
      <div class="btn-row"><a class="btn ghost" href="#/iq">Browse scenarios</a><a class="btn" href="${esc(DOC.iq_url)}" target="_blank" rel="noopener noreferrer">Open trainer ${ICON.ext}<span class="sr"> (opens in a new tab)</span></a></div></div></section>
    <section class="sec" aria-labelledby="th-h"><div class="sec-head"><h2 id="th-h">Browse by theme</h2></div>
      <div class="links">${DOC.themes.map((t) => `<a href="#/catalog?theme=${encodeURIComponent(t)}">${esc(t)} · ${DOC.episodes.filter((e) => e.theme === t).length}</a>`).join('')}</div></section>`;
  };

  /* ----- catalog ----- */
  const DUR = { short: ['Under 6 min', (s) => s < 360], mid: ['6–7 min', (s) => s >= 360 && s < 420], long: ['Over 7 min', (s) => s >= 420] };
  const F = { theme: '', level: '', position: '', age: '', dur: '', pack: false, sort: 'num' };
  const AGES = [...new Set(LESSONS.map((e) => e.lesson.age).filter(Boolean))].sort();
  function catalogItems() {
    let r = DOC.episodes.filter((e) => (!F.theme || e.theme === F.theme) && (!F.pack || e.lesson) && (!F.level || (e.lesson && e.lesson.level === F.level))
      && (!F.position || (e.lesson && (e.lesson.positions || []).includes(F.position))) && (!F.age || (e.lesson && e.lesson.age === F.age)) && (!F.dur || DUR[F.dur][1](e.duration_s)));
    const lv = (e) => (e.lesson ? LV.indexOf(e.lesson.level) : 9);
    const so = { num: (a, b) => a.n - b.n, title: (a, b) => a.title.localeCompare(b.title), short: (a, b) => a.duration_s - b.duration_s, long: (a, b) => b.duration_s - a.duration_s, level: (a, b) => lv(a) - lv(b) || a.n - b.n }[F.sort];
    return r.sort(so);
  }
  const sel = (id, label, opts, val, note = '') => `<div class="field"><label for="${id}">${label}</label><select id="${id}" data-f="${id.slice(2)}">${opts.map(([v, t, dis]) => `<option value="${esc(v)}"${v === val ? ' selected' : ''}${dis ? ' disabled' : ''}>${esc(t)}</option>`).join('')}</select>${note}</div>`;
  V.catalog = (args, qs) => {
    if (qs.has('theme')) F.theme = DOC.themes.includes(qs.get('theme')) ? qs.get('theme') : '';
    const anyPos = LESSONS.some((e) => (e.lesson.positions || []).length);
    return `${head('Library', 'Masterclasses', `All ${DOC.episodes.length} E2A Learn masterclasses. ${SRC.lessons} have a full lesson pack (learning sheet, 3 drills, quiz, coach guide). Masters are unpublished and not embedded in this prototype.`)}
    <div class="toolbar" role="group" aria-label="Filters">
      ${sel('f-theme', 'Theme', [['', 'All themes'], ...DOC.themes.map((t) => [t, t])], F.theme)}
      ${sel('f-level', 'Level', [['', 'All levels'], ...LV.map((l) => [l, l])], F.level)}
      ${sel('f-position', 'Position', [['', anyPos ? 'All positions' : 'All (no tags yet)'], ...DOC.positions.map((p) => [p, p[0].toUpperCase() + p.slice(1)])], F.position)}
      ${sel('f-age', 'Age', [['', AGES.length ? 'All ages' : 'All (no tags yet)'], ...AGES.map((a) => [a, a])], F.age)}
      ${sel('f-dur', 'Duration', [['', 'Any length'], ...Object.entries(DUR).map(([k, v]) => [k, v[0]])], F.dur)}
      ${sel('f-sort', 'Sort by', [['num', 'Episode number'], ['title', 'Title A–Z'], ['level', 'Level'], ['short', 'Shortest first'], ['long', 'Longest first']], F.sort)}
      <label class="check"><input type="checkbox" id="f-pack" ${F.pack ? 'checked' : ''}> With lesson pack</label>
    </div>
    <div class="result-bar"><span id="cat-count" aria-live="polite"></span><button class="linkbtn" type="button" id="f-clear">Clear filters</button></div>
    <div id="cat-grid"></div>`;
  };
  function paintCatalog() {
    const items = catalogItems(), g = $('#cat-grid'); if (!g) return;
    const why = !items.length && (F.position || F.age) ? ` Position and age tags come from the lesson packs (${LESSONS.filter((e) => (e.lesson.positions || []).length || e.lesson.age).length} tagged so far).` : '';
    g.innerHTML = items.length ? `<div class="grid">${items.map((e) => epCard(e)).join('')}</div>` : emptyBox('No masterclass matches these filters', 'Try removing a filter.' + why, '<button class="btn ghost" type="button" data-clear>Clear filters</button>');
    $('#cat-count').innerHTML = `<b>${items.length}</b> of ${DOC.episodes.length} masterclasses`;
  }

  /* ----- search page ----- */
  let searchKind = '';
  V.search = (args, qs) => {
    const q = qs.get('q') || '';
    return `${head('Search', 'Search', 'Titles, chapters, concepts, glossary, drills, assessments, paths and IQ scenarios. Tip: press <kbd>/</kbd> anywhere to search, arrows to move, Enter to open.')}
      <div class="field" style="max-width:640px"><label for="q2">Search query</label><input type="search" id="q2" value="${esc(q)}" placeholder="e.g. drop coverage, closeout, zone" autocomplete="off"></div>
      <div id="sr" class="sec" style="margin-top:20px"></div>`;
  };
  function paintSearch(q) {
    const box = $('#sr'); if (!box) return;
    if (!q.trim()) { box.innerHTML = emptyBox('Type to search', 'Search covers all 60 masterclasses and their chapters, plus every lesson pack, concept, glossary term, drill, assessment, path and IQ scenario in this build.'); return; }
    const all = search(q), kinds = [...new Set(all.map((r) => r.kind))];
    if (searchKind && !kinds.includes(searchKind)) searchKind = '';
    const shown = all.filter((r) => !searchKind || r.kind === searchKind).slice(0, 80);
    box.innerHTML = all.length ? `<div class="result-bar"><span><b>${all.length}</b> results for “${esc(q)}”</span>
      <div class="seg" role="group" aria-label="Filter results by type"><button type="button" data-kind="" aria-pressed="${!searchKind}">All</button>${kinds.map((k) => `<button type="button" data-kind="${k}" aria-pressed="${searchKind === k}">${KIND_LABEL[k]} · ${all.filter((r) => r.kind === k).length}</button>`).join('')}</div></div>
      <ol class="timeline" aria-label="Search results">${shown.map((r) => `<li><span class="k">${KIND_LABEL[r.kind]}</span><span><a href="${r.href}">${hl(r.title, q)}</a><br><span class="muted small">${hl(r.sub, q)}</span></span></li>`).join('')}</ol>`
      : emptyBox(`No results for “${q}”`, 'Check the spelling or try a broader word (for example “zone”, “pick”, “help”).');
    announce(`${all.length} results`);
  }

  /* ----- lesson ----- */
  const TABS = [['sheet', 'Learning sheet'], ['drills', 'Drills'], ['quiz', 'Quiz'], ['coach', 'Coach guide'], ['related', 'Related']];
  function relatedFor(e) {
    const cs = DOC.concepts.filter((c) => conceptEpisodes(c).includes(e.id) || (e.lesson && (e.lesson.concepts || []).includes(c.id)));
    const gs = new Set(DOC.glossary.filter((t) => t.episodes.includes(e.id)).map((t) => t.id));
    cs.forEach((c) => c.glossary.forEach((g) => gs.add(g)));
    const as = DOC.assessments.filter((a) => a.concepts.some((c) => cs.some((x) => x.id === c)) || a.items.some((it) => it.source === e.id));
    return { cs, gs: [...gs].map((g) => GL.get(g)).filter(Boolean), as, iq: DOC.iq.filter((q) => q.episode === e.id) };
  }
  V.lesson = ([id], qs) => {
    const e = EP.get(id);
    if (!e) return `${head('Lesson', 'Lesson not found')}${emptyBox(`No masterclass with id “${id}”`, 'The link may be old. Browse the library instead.', '<a class="btn" href="#/catalog">Open the library</a>')}`;
    visit('lesson', e.id);
    const l = e.lesson, tab = TABS.some((t) => t[0] === qs.get('tab')) ? qs.get('tab') : 'sheet';
    const p = lessonPct(e), w = new Set(watched(e)), focusCh = qs.has('ch') ? +qs.get('ch') : -1;
    const rel = relatedFor(e);
    const chapters = e.chapters.length ? `<ol class="ch">${e.chapters.map((c, i) => `<li${i === focusCh ? ' style="background:var(--gold-soft)"' : ''} id="ch-${i}"><span class="tc">${c.tc}</span><label><input type="checkbox" data-ch="${i}" ${w.has(i) ? 'checked' : ''}><span class="ct">${esc(c.title.toLowerCase())}</span><span class="sr"> at ${c.tc}, mark as watched</span></label></li>`).join('')}</ol>`
      : '<p class="muted">No chapter cards for this master.</p>';
    const top = `<nav class="crumb" aria-label="Breadcrumb"><a href="#/catalog">Masterclasses</a> / <a href="#/catalog?theme=${encodeURIComponent(e.theme)}">${esc(e.theme)}</a> / ${e.id}</nav>
    <div class="lesson-top"><div>
      <div class="video" role="img" aria-label="Video placeholder: the master video is private and not embedded">
        <div><div class="play">${ICON.play}</div><strong>Video placeholder</strong><span>Master ${e.id} ${esc(e.version)} · ${esc(e.duration.split('.')[0])} · private and unpublished, not embedded in this prototype. Chapter timecodes are the master's real ones.</span></div></div>
      <div class="lesson-title"><div><p class="eyebrow">${e.id} · ${esc(e.theme)}</p><h1 tabindex="-1">${esc(e.title)}</h1></div>
        <div class="btn-row" style="flex-wrap:nowrap">${favBtn('lesson:' + e.id, e.title)}<div class="ring" style="--p:${p}" role="img" aria-label="${p}% complete" id="ring"><span>${p}%</span></div></div></div>
      <div class="meta"><span>Duration <b>${esc(e.duration.split('.')[0])}</b></span><span>Chapters <b>${e.chapters.length}</b></span>${l ? `<span>Level <b>${esc(l.level)}</b></span><span>Category <b>${esc(l.category || '')}</b></span>${l.age ? `<span>Age <b>${esc(l.age)}</b></span>` : ''}${(l.positions || []).length ? `<span>Positions <b>${esc(l.positions.join(', '))}</b></span>` : ''}` : ''}</div>
      <div class="chips">${status(l ? l.status : 'Lesson pack not built')}<span class="chip">${esc(e.status)}</span></div>
      ${l ? `<div class="panel" style="margin-top:16px"><h2 style="font-size:16px;margin-bottom:6px">What you will learn</h2>${list(l.summary.objectives)}</div>` : ''}
    </div>
    <aside class="side-stack" aria-label="Lesson outline">
      <section class="panel" aria-labelledby="chh"><div class="sec-head" style="margin-bottom:6px"><h2 id="chh" style="font-size:16px">Chapters</h2><span class="muted small" id="chcount">${w.size}/${e.chapters.length} watched</span></div>${chapters}</section>
      ${l ? `<section class="panel" aria-labelledby="prh"><h2 id="prh" style="font-size:16px;margin-bottom:6px">Prerequisites</h2><ul class="clean prereq">${(l.prerequisites || []).map((x) => `<li>${esc(x).replace(/E2AL-\d{3}/g, (m) => (EP.has(m) ? `<a href="#/lesson/${m}">${m}</a>${completed(EP.get(m)) ? ' ✓' : ''}` : m))}</li>`).join('') || '<li>None listed</li>'}</ul></section>` : ''}
    </aside></div>`;
    if (!l) {
      return top + `<section class="sec">${emptyBox('Lesson pack not built yet', `This masterclass has chapters but no learning sheet, drills or quiz yet (${SRC.lessons} of ${DOC.episodes.length} packs exist). The pack appears here when it is added to <code>docs/e2a-learn/pilot-resources/out/lessons.json</code>.`, '<a class="btn ghost" href="#/catalog?theme=' + encodeURIComponent(e.theme) + '">Same theme</a>')}</section>` + relatedHtml(e, rel);
    }
    return top + `<div class="tabs" role="tablist" aria-label="Lesson sections">${TABS.map(([k, t]) => `<button role="tab" type="button" id="tab-${k}" aria-controls="panel-${k}" aria-selected="${k === tab}" tabindex="${k === tab ? 0 : -1}" data-tab="${k}">${t}</button>`).join('')}</div>
      ${TABS.map(([k]) => `<section role="tabpanel" id="panel-${k}" aria-labelledby="tab-${k}" tabindex="0" ${k === tab ? '' : 'hidden'}>${lessonPanel(e, k, rel)}</section>`).join('')}`;
  };
  function lessonPanel(e, k, rel) {
    const l = e.lesson, s = l.summary || {};
    if (k === 'sheet') return `<div class="sheet">
      ${[['Principles', s.principles], ['Player reads', s.player_reads], ['Responsibilities', s.responsibilities], ['Common mistakes', s.common_mistakes], ['Defensive responses', s.defensive_responses], ['Coaching points', s.coaching_points]]
        .filter(([, a]) => a && a.length).map(([t, a]) => `<div class="panel"><h3>${t}</h3>${list(a)}</div>`).join('')}</div>
      ${(l.review_notes || []).length ? `<div class="note"><b>Coach review notes (debatable points):</b>${list(l.review_notes)}</div>` : ''}`;
    if (k === 'drills') return l.drills.map((d, i) => drillHtml(e, d, i, true)).join('');
    if (k === 'quiz') {
      const sc = quizScore(e);
      return `<p class="muted" id="quizscore" aria-live="polite">${sc.done}/${l.quiz.length} answered · ${sc.right} correct</p>${l.quiz.map((q, i) => quizItem(e, q, i)).join('')}`;
    }
    if (k === 'coach') {
      const g = l.coach_guide || {};
      return `<div class="sheet"><div class="panel"><h3>When to teach it</h3><p>${esc(g.when || '—')}</p></div><div class="panel"><h3>Make it simpler</h3><p>${esc(g.simplify || '—')}</p></div><div class="panel"><h3>Make it harder</h3><p>${esc(g.harder || '—')}</p></div></div>
      <div class="note">Audience tags: ${(l.paths || []).map((p) => esc(p)).join(', ') || '—'}. Practice plans and the coach toolkit belong to the coaches workstream; this guide comes from the lesson pack.</div>`;
    }
    return relatedHtml(e, rel, true);
  }
  function relatedHtml(e, rel, inTab = false) {
    const block = (t, body) => `<section class="panel"><h2 style="font-size:16px;margin-bottom:10px">${t}</h2>${body}</section>`;
    const same = DOC.episodes.filter((x) => x.theme === e.theme && x.id !== e.id).slice(0, 6);
    return `<div class="${inTab ? '' : 'sec '}two">
      ${block('Concepts', SRC.concepts === null ? '<p class="muted small">Concept library not in this build yet.</p>' : rel.cs.length ? `<div class="links">${rel.cs.map((c) => `<a href="#/concept/${c.id}">${esc(c.name)}</a>`).join('')}</div>` : '<p class="muted small">No concept linked to this masterclass yet.</p>')}
      ${block('Glossary', SRC.glossary === null ? '<p class="muted small">Glossary not in this build yet.</p>' : rel.gs.length ? `<div class="links">${rel.gs.map((t) => `<a href="#/glossary/${t.id}">${esc(t.term)}</a>`).join('')}</div>` : '<p class="muted small">No glossary term linked yet.</p>')}
      ${block('Assessments', rel.as.length ? `<div class="links">${rel.as.map((a) => `<a href="#/assessment/${a.id}">${esc(a.title)}</a>`).join('')}</div>` : '<p class="muted small">No assessment linked yet.</p>')}
      ${block('Basketball IQ', rel.iq.length ? `<ul class="clean">${rel.iq.map((q) => `<li><a href="#/iq?focus=${q.id}">${esc(q.situation)}</a> <span class="muted small">Level ${q.level}</span></li>`).join('')}</ul>` : '<p class="muted small">No IQ scenario from this masterclass yet.</p>')}
    </div>
    <section class="sec"><div class="sec-head"><h2>More in ${esc(e.theme)}</h2></div><div class="rail">${same.map((x) => epCard(x)).join('')}</div></section>`;
  }
  function drillHtml(e, d, i, compact) {
    const key = `drill:${e.id}:${i + 1}`;
    return `<article class="panel drill" aria-labelledby="dr-${i}">
      <div><div class="sec-head" style="margin-bottom:4px"><div><p class="eyebrow">Drill ${i + 1} · ${esc(d.stage)}</p><h3 id="dr-${i}" style="font-size:18px">${compact ? `<a href="#/drill/${e.id}/${i + 1}" style="color:inherit">${esc(d.name)}</a>` : esc(d.name)}</h3></div>${favBtn(key, d.name)}</div>
        <p>${esc(d.objective)}</p>
        <dl class="kv"><dt>Players</dt><dd>${esc(d.players)}</dd><dt>Space</dt><dd>${esc(d.space)}</dd><dt>Time</dt><dd>${esc(d.time || '—')}</dd><dt>Success</dt><dd>${esc(Array.isArray(d.success) ? d.success.join(' ') : d.success || '—')}</dd></dl>
        <details class="more"${compact ? '' : ' open'}><summary>Organisation, rules, corrections, progressions</summary>
          ${[['Organisation', d.organization], ['Development', d.development], ['Rules', d.rules], ['Corrections', d.corrections], ['Progressions', d.progressions]].map(([t, a]) => `<h4 class="eyebrow" style="margin-top:12px">${t}</h4>${list(Array.isArray(a) ? a : a ? [a] : [])}`).join('')}
        </details></div>
      <figure class="dsvg" style="margin:0">${d.svg || '<div class="empty">Diagram missing</div>'}<figcaption class="muted small">Diagram: ${esc(d.name)} (generated court diagram)</figcaption></figure>
    </article>`;
  }
  function quizItem(e, q, i) {
    const a = answers(e)[i], done = a !== undefined;
    return `<div class="q" data-q="${i}"><fieldset><legend>${i + 1}. ${esc(q.situation)}</legend>
      ${q.options.map((o, k) => `<button type="button" class="opt${done && k === q.answer ? ' right' : ''}${done && +a === k && k !== q.answer ? ' wrong' : ''}" data-opt="${k}" aria-pressed="${done && +a === k}"><span class="l">${'ABCDEF'[k]}</span><span>${esc(o)}</span></button>`).join('')}
      </fieldset>${done ? `<p class="fb" role="status"><b class="${+a === q.answer ? 'okt">Correct.' : 'badt">Not quite.'}</b> ${esc(q.why)}</p>` : ''}</div>`;
  }

  /* ----- drills ----- */
  const DF = { stage: '', players: '', space: '', q: '' };
  const ALL_DRILLS = LESSONS.flatMap((e) => e.lesson.drills.map((d, i) => ({ e, d, i })));
  V.drills = () => {
    const uniq = (k) => [...new Set(ALL_DRILLS.map((x) => x.d[k]))].sort();
    if (!ALL_DRILLS.length) return head('Library', 'Drill library') + emptyBox('No drills yet', 'Drills come from the lesson packs; none are in this build.');
    return `${head('Library', 'Drill library', `${ALL_DRILLS.length} drills from ${LESSONS.length} lesson packs, each with a court diagram. Player and space groups are approximate, derived from the drill text.`)}
    <div class="toolbar" role="group" aria-label="Drill filters" style="grid-template-columns:repeat(4,minmax(0,1fr))">
      <div class="field grow"><label for="d-q">Find a drill</label><input type="search" id="d-q" value="${esc(DF.q)}" placeholder="Name or objective"></div>
      ${sel('d-stage', 'Stage', [['', 'All stages'], ...uniq('stage').map((s) => [s, s])], DF.stage)}
      ${sel('d-players', 'Players', [['', 'Any number'], ...uniq('players_bucket').map((s) => [s, s])], DF.players)}
      ${sel('d-space', 'Space', [['', 'Any space'], ...uniq('space_bucket').map((s) => [s, s])], DF.space)}
    </div><div class="result-bar"><span id="dr-count" aria-live="polite"></span></div><div id="dr-grid"></div>`;
  };
  function paintDrills() {
    const g = $('#dr-grid'); if (!g) return;
    const q = norm(DF.q);
    const r = ALL_DRILLS.filter(({ d }) => (!DF.stage || d.stage === DF.stage) && (!DF.players || d.players_bucket === DF.players) && (!DF.space || d.space_bucket === DF.space) && (!q || norm(d.name + ' ' + d.objective).includes(q)));
    g.innerHTML = r.length ? `<div class="grid">${r.map(({ e, d, i }) => `<a class="card" href="#/drill/${e.id}/${i + 1}"><div class="thumb" style="aspect-ratio:4/3;background:#0f2246">${d.svg.replace('<svg ', '<svg class="court" preserveAspectRatio="xMidYMid meet" aria-hidden="true" ')}</div><div class="body"><span class="id">${e.id} · drill ${i + 1}</span><span class="t">${esc(d.name)}</span><span class="muted small">${esc(d.objective)}</span><span class="chips"><span class="chip gold">${esc(d.stage)}</span><span class="chip">${esc(d.players_bucket)}</span><span class="chip">${esc(d.space_bucket)}</span></span></div></a>`).join('')}</div>`
      : emptyBox('No drill matches', 'Remove a filter to see more drills.');
    $('#dr-count').innerHTML = `<b>${r.length}</b> of ${ALL_DRILLS.length} drills`;
  }
  V.drill = ([id, k]) => {
    const e = EP.get(id), i = +k - 1, d = e && e.lesson && e.lesson.drills[i];
    if (!d) return head('Drill', 'Drill not found') + emptyBox('This drill does not exist', 'The link may be old.', '<a class="btn" href="#/drills">Drill library</a>');
    visit('drill', `${id}/${k}`);
    return `<nav class="crumb" aria-label="Breadcrumb"><a href="#/drills">Drills</a> / <a href="#/lesson/${e.id}?tab=drills">${e.id}</a> / Drill ${k}</nav>
      ${head(`${e.id} · ${e.title}`, esc(d.name))}${drillHtml(e, d, i, false)}
      <div class="btn-row" style="margin-top:16px"><a class="btn ghost" href="#/lesson/${e.id}?tab=drills">All drills of this lesson</a>${status(e.lesson.status)}</div>`;
  };

  /* ----- paths ----- */
  const PF = { audience: '', position: '' };
  V.paths = () => {
    const fb = SRC.paths_fallback;
    return `${head('Learn', 'Learning paths', fb ? `<b>Auto paths:</b> <code>${CONTENT_DIR}paths.json</code> is not in this build yet, so these paths are generated from the audience tags of the lesson packs, ordered Beginner → Advanced.` : `${DOC.paths.length} curated paths. A step is done when its lesson is complete (all chapters + quiz) or its assessment is passed.`)}
    <div class="toolbar" role="group" aria-label="Path filters" style="grid-template-columns:repeat(2,minmax(0,220px))">
      ${sel('p-audience', 'Audience', [['', 'Everyone'], ['players', 'Players'], ['coaches', 'Coaches']], PF.audience)}
      ${sel('p-position', 'Position', [['', 'Any position'], ...DOC.positions.map((p) => [p, p[0].toUpperCase() + p.slice(1)])], PF.position)}
    </div><div id="pa-grid"></div>`;
  };
  function paintPaths() {
    const g = $('#pa-grid'); if (!g) return;
    const r = DOC.paths.filter((p) => (!PF.audience || p.audience === PF.audience) && (!PF.position || p.position === PF.position || p.position === 'all'));
    g.innerHTML = r.length ? `<div class="grid wide">${r.map(pathCard).join('')}</div>` : emptyBox(DOC.paths.length ? 'No path for this audience' : 'No learning paths yet', DOC.paths.length ? 'Try another filter.' : 'No paths.json and no lesson audiences in this build.');
  }
  V.path = ([id]) => {
    const p = PA.get(id);
    if (!p) return head('Learning path', 'Path not found') + emptyBox(`No path “${id}”`, 'The link may be old.', '<a class="btn" href="#/paths">All paths</a>');
    visit('path', id);
    const done = p.steps.filter(stepDone).length, nx = p.steps.find((s) => !stepDone(s));
    const nxHref = nx ? (nx.lesson ? `#/lesson/${nx.lesson}` : `#/assessment/${nx.assessment}`) : '';
    return `<nav class="crumb" aria-label="Breadcrumb"><a href="#/paths">Learning paths</a> / ${esc(p.name)}</nav>
    ${head(p.audience === 'coaches' ? 'Path for coaches' : 'Path for players', esc(p.name), esc(p.description || ''), favBtn('path:' + p.id, p.name))}
    <div class="chips" style="margin-bottom:16px"><span class="chip gold">${done}/${p.steps.length} steps done</span>${p.age ? `<span class="chip">${esc(p.age)}</span>` : ''}${p.position ? `<span class="chip">${esc(p.position)}</span>` : ''}${status(p.status)}</div>
    ${nx ? `<a class="btn" href="${nxHref}">${done ? 'Continue' : 'Start'} path ${ICON.play}</a>` : '<p class="pass">Path complete. Well done.</p>'}
    <div class="panel" style="margin-top:18px"><ol class="steps">${p.steps.map((s) => {
      if (s.lesson) { const e = EP.get(s.lesson); return `<li class="${stepDone(s) ? 'done' : ''}"><div class="st"><a href="#/lesson/${e.id}">${e.id} · ${esc(e.title)}</a>${e.lesson ? levelChip(e.lesson.level) : '<span class="chip">No pack yet</span>'}<span class="muted small">${lessonPct(e)}% · ${esc(e.duration.split('.')[0])}</span></div></li>`; }
      const a = AS.get(s.assessment); return `<li class="${stepDone(s) ? 'done' : ''}"><div class="st"><span class="chip gold">Assessment</span><a href="#/assessment/${a.id}">${esc(a.title)}</a><span class="muted small">pass ${Math.round(a.pass_mark * 100)}%${bestAttempt(a.id) ? ' · best ' + Math.round(bestAttempt(a.id).score * 100) + '%' : ''}</span></div></li>`;
    }).join('')}</ol></div>`;
  };

  /* ----- assessments ----- */
  let RUN = null; // {id, i, answers:[]}
  V.assessments = () => {
    if (SRC.assessments === null) return head('Learn', 'Assessments') + missing('assessments.json', 'assessments');
    if (!DOC.assessments.length) return head('Learn', 'Assessments') + emptyBox('No assessments yet', 'assessments.json is empty.');
    const p = DOC.assessments.filter(passed).length;
    return `${head('Learn', 'Assessments', `${DOC.assessments.length} assessments · ${p} passed. Each has a pass mark; after submitting you can review every mistake with the explanation and the source masterclass.`)}
      <div class="grid wide">${DOC.assessments.map((a) => asCard(a)).join('')}</div>`;
  };
  V.assessment = ([id], qs) => {
    const a = AS.get(id);
    if (!a) return head('Assessment', 'Assessment not found') + emptyBox(`No assessment “${id}”`, SRC.assessments === null ? 'assessments.json is not in this build.' : 'The link may be old.', '<a class="btn" href="#/assessments">All assessments</a>');
    if (qs.get('do') === 'take') { if (!RUN || RUN.id !== id || RUN.done) RUN = { id, i: 0, answers: [] }; return takeHtml(a); }
    if (qs.get('do') === 'result' && RUN && RUN.id === id && RUN.done) return resultHtml(a);
    visit('assessment', id);
    const r = S.assess[id], b = r && r.best;
    return `<nav class="crumb" aria-label="Breadcrumb"><a href="#/assessments">Assessments</a> / ${esc(a.id)}</nav>
      ${head('Assessment', esc(a.title), `${plural(a.items.length, 'question')} · pass mark ${Math.round(a.pass_mark * 100)}% · ${a.concepts.map((c) => CON.get(c)?.name || c).join(', ') || 'general'}`)}
      <div class="chips" style="margin-bottom:16px">${levelChip(a.level)}${status(a.status)}</div>
      <div class="btn-row"><a class="btn" href="#/assessment/${a.id}?do=take">${b ? 'Retake' : 'Start'} assessment</a></div>
      ${r ? `<section class="sec"><h2>Your attempts</h2><ol class="timeline">${r.attempts.slice(0, 10).map((t) => `<li><time>${esc(t.t.slice(0, 16).replace('T', ' '))}</time><span>${t.right}/${t.total} · ${Math.round(t.score * 100)}% <span class="${t.score >= a.pass_mark ? 'pass">passed' : 'failt">not passed'}</span></span></li>`).join('')}</ol></section>` : ''}`;
  };
  function takeHtml(a) {
    const i = RUN.i, it = a.items[i], ch = RUN.answers[i];
    return `<nav class="crumb" aria-label="Breadcrumb"><a href="#/assessment/${a.id}">${esc(a.title)}</a> / Question ${i + 1}</nav>
      <p class="eyebrow">Question ${i + 1} of ${a.items.length}</p><h1 tabindex="-1" style="font-size:clamp(22px,3vw,30px);text-transform:none;font-family:var(--body);font-weight:700">${esc(it.situation)}</h1>
      <div class="stepper" role="progressbar" aria-label="Assessment progress" aria-valuemin="0" aria-valuemax="${a.items.length}" aria-valuenow="${i}"><i style="width:${(100 * i) / a.items.length}%"></i></div>
      <div class="q"><fieldset><legend class="sr">Choose one answer</legend>${it.options.map((o, k) => `<button type="button" class="opt${ch === k ? ' selected' : ''}" data-aopt="${k}" aria-pressed="${ch === k}"><span class="l">${'ABCDEF'[k]}</span><span>${esc(o)}</span></button>`).join('')}</fieldset></div>
      <div class="btn-row" style="margin-top:16px">${i ? '<button class="btn quiet" type="button" data-anav="-1">Back</button>' : ''}<button class="btn" type="button" data-anav="1" ${ch === undefined ? 'disabled' : ''}>${i === a.items.length - 1 ? 'Submit' : 'Next'}</button><a class="btn ghost" href="#/assessment/${a.id}">Quit</a></div>`;
  }
  function resultHtml(a) {
    const right = a.items.filter((it, k) => RUN.answers[k] === it.answer).length, score = right / a.items.length, ok = score >= a.pass_mark;
    const wrong = a.items.map((it, k) => ({ it, k })).filter(({ it, k }) => RUN.answers[k] !== it.answer);
    return `<nav class="crumb" aria-label="Breadcrumb"><a href="#/assessment/${a.id}">${esc(a.title)}</a> / Result</nav>
      ${head('Result', esc(a.title))}
      <div class="panel score"><span class="big">${Math.round(score * 100)}%</span><div><p class="${ok ? 'pass">Passed' : 'failt">Not passed yet'}</p><p class="muted">${right} of ${a.items.length} correct · pass mark ${Math.round(a.pass_mark * 100)}%</p></div></div>
      <section class="sec"><h2>${wrong.length ? 'Review your mistakes' : 'No mistakes'}</h2>
      ${wrong.map(({ it, k }) => `<div class="q"><p><b>${k + 1}. ${esc(it.situation)}</b></p><p class="fb"><b class="badt">Your answer:</b> ${esc(it.options[RUN.answers[k]])}<br><b class="okt">Correct:</b> ${esc(it.options[it.answer])}</p><p class="fb">${esc(it.why || '')}${it.source ? ` · Source: ${lessonLink(it.source)}` : ''}</p></div>`).join('') || '<p class="muted">Every answer was correct.</p>'}</section>
      <div class="btn-row sec"><a class="btn" href="#/assessment/${a.id}?do=take" data-retake>Retake</a><a class="btn ghost" href="#/assessments">All assessments</a></div>`;
  }

  /* ----- concepts ----- */
  const CF = { level: '', q: '' };
  V.concepts = () => {
    if (SRC.concepts === null) return head('Library', 'Concept library') + missing('concepts.json', 'concepts');
    if (!DOC.concepts.length) return head('Library', 'Concept library') + emptyBox('No concepts yet', 'concepts.json is empty.');
    return `${head('Library', 'Concept library', `${DOC.concepts.length} tactical concepts linked to masterclasses, glossary terms and assessments. Mastery comes from your quiz and assessment answers.`)}
      <div class="toolbar" role="group" aria-label="Concept filters" style="grid-template-columns:minmax(0,2fr) minmax(0,1fr)">
        <div class="field"><label for="c-q">Filter concepts</label><input type="search" id="c-q" value="${esc(CF.q)}" placeholder="Name or category"></div>
        ${sel('c-level', 'Level', [['', 'All levels'], ...LV.map((l) => [l, l])], CF.level)}</div><div id="co-grid"></div>`;
  };
  function paintConcepts() {
    const g = $('#co-grid'); if (!g) return;
    const q = norm(CF.q);
    const r = DOC.concepts.filter((c) => (!CF.level || c.level === CF.level) && (!q || norm(c.name + ' ' + c.category + ' ' + c.summary).includes(q)));
    const cats = [...new Set(r.map((c) => c.category || 'Other'))].sort();
    g.innerHTML = r.length ? cats.map((cat) => `<section class="sec" style="margin-top:22px"><h2 style="margin-bottom:12px">${esc(cat)}</h2><div class="grid wide">${r.filter((c) => (c.category || 'Other') === cat).map((c) => {
      const m = mastery(c);
      return `<a class="card" href="#/concept/${c.id}"><div class="body"><span class="t">${esc(c.name)}</span><span class="muted small">${esc(c.summary)}</span><span class="chips">${levelChip(c.level)}<span class="chip">${plural(conceptEpisodes(c).length, 'masterclass', 'masterclasses')}</span>${m.pct === null ? '<span class="chip">Not started</span>' : `<span class="chip ${m.pct >= 60 ? 'ok' : 'warn'}">Mastery ${m.pct}%</span>`}</span></div></a>`;
    }).join('')}</div></section>`).join('') : emptyBox('No concept matches', 'Try another word or level.');
  }
  V.concept = ([id]) => {
    const c = CON.get(id);
    if (!c) return head('Concept', 'Concept not found') + emptyBox(`No concept “${id}”`, SRC.concepts === null ? 'concepts.json is not in this build.' : 'The link may be old.', '<a class="btn" href="#/concepts">Concept library</a>');
    visit('concept', id);
    const m = mastery(c), eps = conceptEpisodes(c).map((x) => EP.get(x)), as = conceptAssessments(c), iq = DOC.iq.filter((q) => q.concepts.includes(c.id));
    return `<nav class="crumb" aria-label="Breadcrumb"><a href="#/concepts">Concepts</a> / ${esc(c.name)}</nav>
      ${head(c.category || 'Concept', esc(c.name), esc(c.summary), favBtn('concept:' + c.id, c.name))}
      <div class="chips" style="margin-bottom:16px">${levelChip(c.level)}${m.pct === null ? '<span class="chip">Mastery: not started</span>' : `<span class="chip ${m.pct >= 60 ? 'ok' : 'warn'}">Mastery ${m.pct}% (${m.right}/${m.done})</span>`}${status(c.status)}</div>
      <div class="two"><section class="panel"><h2 style="font-size:16px;margin-bottom:8px">Key points</h2>${list(c.key_points)}</section>
      <section class="panel"><h2 style="font-size:16px;margin-bottom:8px">Glossary</h2>${c.glossary.length ? `<div class="links">${c.glossary.map((g) => `<a href="#/glossary/${g}">${esc(GL.get(g).term)}</a>`).join('')}</div>` : '<p class="muted small">No glossary terms linked.</p>'}
      <h2 style="font-size:16px;margin:16px 0 8px">Assessments</h2>${as.length ? `<div class="links">${as.map((a) => `<a href="#/assessment/${a.id}">${esc(a.title)}${passed(a) ? ' ✓' : ''}</a>`).join('')}</div>` : '<p class="muted small">No assessment for this concept yet.</p>'}
      <h2 style="font-size:16px;margin:16px 0 8px">Basketball IQ</h2>${iq.length ? `<ul class="clean">${iq.map((q) => `<li><a href="#/iq?focus=${q.id}">${esc(q.situation)}</a></li>`).join('')}</ul>` : '<p class="muted small">No IQ scenario tagged with this concept.</p>'}</section></div>
      <section class="sec"><div class="sec-head"><h2>Masterclasses</h2></div>${eps.length ? `<div class="grid">${eps.map((e) => epCard(e)).join('')}</div>` : emptyBox('No masterclass linked', 'This concept has no episode references yet.')}</section>`;
  };

  /* ----- glossary ----- */
  let GQ = '';
  V.glossary = ([id]) => {
    if (SRC.glossary === null) return head('Library', 'Tactical glossary') + missing('glossary.json', 'glossary');
    if (!DOC.glossary.length) return head('Library', 'Tactical glossary') + emptyBox('No terms yet', 'glossary.json is empty.');
    if (id) { visit('term', id); GQ = ''; }
    return `${head('Library', 'Tactical glossary', `${DOC.glossary.length} terms used in the masterclasses, with related terms and the episodes where they appear.`)}
      <div class="field" style="max-width:420px;margin-bottom:12px"><label for="g-q">Filter terms</label><input type="search" id="g-q" value="${esc(GQ)}" placeholder="e.g. drop, tag, skip"></div>
      <div id="gl-list"></div>`;
  };
  function paintGlossary(focusId) {
    const box = $('#gl-list'); if (!box) return;
    const q = norm(GQ);
    const r = DOC.glossary.filter((t) => !q || norm(t.term + ' ' + t.definition).includes(q));
    const letter = (t) => (/[a-z]/i.test(t.term[0]) ? t.term[0].toUpperCase() : '#');
    const letters = [...new Set(r.map(letter))];
    box.innerHTML = r.length ? `<nav class="az" aria-label="Jump to letter">${'ABCDEFGHIJKLMNOPQRSTUVWXYZ#'.split('').map((L) => (letters.includes(L) ? `<a href="#" data-letter="${L}" aria-label="Terms starting with ${L}">${L}</a>` : `<span aria-hidden="true">${L}</span>`)).join('')}</nav>
      <p class="muted small" aria-live="polite">${plural(r.length, 'term')}</p>
      ${letters.map((L) => `<h2 class="letter" id="L-${L}">${L}</h2>${r.filter((t) => letter(t) === L).map((t) => `<div class="gl-item" id="t-${t.id}"${t.id === focusId ? ' style="background:var(--gold-soft);border-radius:12px;padding:16px"' : ''}><dl class="gl"><dt>${esc(t.term)} ${favBtn('term:' + t.id, t.term)}</dt><dd>${esc(t.definition)}</dd></dl>
        <div class="chips" style="margin-top:8px">${t.related.map((x) => (GL.has(x) ? `<a class="chip" href="#/glossary/${x}">→ ${esc(GL.get(x).term)}</a>` : CON.has(x) ? `<a class="chip" href="#/concept/${x}">Concept: ${esc(CON.get(x).name)}</a>` : '')).join('')}${t.episodes.map((x) => `<a class="chip gold" href="#/lesson/${x}">${x}</a>`).join('')}${status(t.status)}</div></div>`).join('')}`).join('')}`
      : emptyBox('No term matches', 'Try a shorter word.');
    if (focusId) { const el = $('#t-' + CSS.escape(focusId)); if (el) el.scrollIntoView({ block: 'start' }); }
  }

  /* ----- IQ ----- */
  const IF = { mode: '', concept: '', level: '' };
  V.iq = (args, qs) => {
    const focus = qs.get('focus');
    const modes = [...new Set(DOC.iq.map((q) => q.mode))].sort();
    const concepts = [...new Set(DOC.iq.flatMap((q) => q.concepts))];
    const inferred = DOC.iq.some((q) => q.mode_source === 'side');
    if (focus) { IF.mode = ''; IF.concept = ''; IF.level = ''; }
    return `${head('Train', 'Basketball IQ', `Decision scenarios built and validated against the real plays of the masterclasses. Play them in the interactive trainer (separate artifact, opens in a new tab).`, `<a class="btn" href="${esc(DOC.iq_url)}" target="_blank" rel="noopener noreferrer">Open IQ trainer ${ICON.ext}<span class="sr"> (opens in a new tab)</span></a>`)}
      ${DOC.iq.length ? `<div class="toolbar" role="group" aria-label="IQ filters" style="grid-template-columns:repeat(3,minmax(0,1fr))">
        ${sel('i-mode', 'Mode', [['', 'All modes'], ...modes.map((m) => [m, m])], IF.mode)}
        ${sel('i-concept', 'Concept', [['', concepts.length ? 'All concepts' : 'All (no concept tags yet)'], ...concepts.map((c) => [c, CON.get(c)?.name || c]), ['__none', 'Untagged']], IF.concept)}
        ${sel('i-level', 'Level', [['', 'All levels'], ['1', 'Level 1'], ['2', 'Level 2'], ['3', 'Level 3']], IF.level)}</div>
        ${inferred ? '<p class="muted small">Mode not set in the scenario file yet: shown as offense/defense read from each question\'s side.</p>' : ''}
        <div class="result-bar"><span id="iq-count" aria-live="polite"></span></div><div id="iq-grid" data-focus="${esc(focus || '')}"></div>`
      : emptyBox('No IQ scenarios in this build', '<code>interactive/learn-iq/scenarios.json</code> was not found or is empty.')}`;
  };
  function paintIq() {
    const g = $('#iq-grid'); if (!g) return;
    const focus = g.dataset.focus;
    const r = DOC.iq.filter((q) => (!IF.mode || q.mode === IF.mode) && (!IF.level || q.level === +IF.level) && (!IF.concept || (IF.concept === '__none' ? !q.concepts.length : q.concepts.includes(IF.concept))));
    g.innerHTML = r.length ? `<div class="grid wide">${r.map((q) => `<article class="card" id="iq-${esc(q.id)}"${q.id === focus ? ' style="border-color:var(--gold)"' : ''}><div class="body">
      <span class="id">${esc(q.id)} · <a href="#/lesson/${q.episode}">${q.episode}</a></span><span class="t">${esc(q.situation)}</span><span class="muted small">${esc(q.prompt)}</span>
      <span class="chips"><span class="chip gold" aria-label="Level ${q.level} of 3">Level ${q.level} ${'●'.repeat(q.level)}${'○'.repeat(3 - q.level)}</span><span class="chip">${esc(q.mode)}</span>${q.concepts.map((c) => `<a class="chip" href="#/concept/${c}">${esc(CON.get(c)?.name || c)}</a>`).join('')}</span>
      <a class="small" href="${esc(DOC.iq_url)}" target="_blank" rel="noopener noreferrer">Play in the trainer ↗<span class="sr"> (opens in a new tab)</span></a></div></article>`).join('')}</div>` : emptyBox('No scenario matches', 'Remove a filter.');
    $('#iq-count').innerHTML = `<b>${r.length}</b> of ${DOC.iq.length} scenarios`;
    if (focus) { const el = $('#iq-' + CSS.escape(focus)); if (el) el.scrollIntoView({ block: 'center' }); }
  }

  /* ----- progress ----- */
  V.progress = () => {
    const st = streak(), totCh = DOC.episodes.reduce((s, e) => s + e.chapters.length, 0), w = DOC.episodes.reduce((s, e) => s + watched(e).length, 0);
    let qr = 0, qd = 0; LESSONS.forEach((e) => { const q = quizScore(e); qr += q.right; qd += q.done; });
    const comp = DOC.episodes.filter(completed).length, star = DOC.episodes.filter((e) => started(e) && !completed(e));
    const ap = DOC.assessments.filter(passed).length, at = DOC.assessments.filter((a) => bestAttempt(a.id)).length;
    const rec = recommendations(6);
    const days = []; for (let i = 27; i >= 0; i--) { const d = new Date(); d.setDate(d.getDate() - i); const k = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; days.push([k, S.days.includes(k)]); }
    const bar = (label, href, pct, txt, low) => `<div class="barrow">${href ? `<a href="${href}" title="${esc(label)}">${esc(label)}</a>` : `<span class="n" title="${esc(label)}">${esc(label)}</span>`}<div class="track" role="img" aria-label="${esc(label)} ${txt}"><i class="${low ? 'low' : ''}" style="width:${pct}%"></i></div><span class="v">${txt}</span></div>`;
    const cm = DOC.concepts.map((c) => ({ c, m: mastery(c) }));
    return `${head('My learning', 'Progress', 'Everything is stored only in this browser (no account). Export it from Data &amp; settings.')}
    <div class="kpis">
      <div class="kpi"><b>${comp}</b><span>Masterclasses done</span><small>${star.length} in progress</small></div>
      <div class="kpi"><b>${w}<span style="font-size:18px;color:var(--mute)">/${totCh}</span></b><span>Chapters watched</span><small>${totCh ? Math.round((100 * w) / totCh) : 0}% of the library</small></div>
      <div class="kpi"><b>${qd ? Math.round((100 * qr) / qd) : 0}%</b><span>Quiz accuracy</span><small>${qr}/${qd} correct</small></div>
      <div class="kpi"><b>${ap}<span style="font-size:18px;color:var(--mute)">/${DOC.assessments.length}</span></b><span>Assessments passed</span><small>${at} attempted</small></div>
      <div class="kpi"><b>${st.cur}</b><span>Day streak</span><small>best ${st.best} · ${plural(st.total, 'active day')}</small></div>
    </div>
    <section class="sec panel" aria-labelledby="days-h"><h2 id="days-h" style="font-size:16px;margin-bottom:10px">Last 28 days</h2><div class="days" role="img" aria-label="${days.filter((d) => d[1]).length} active days in the last 28">${days.map(([k, on]) => `<i class="${on ? 'on' : ''}" title="${k}${on ? ' · active' : ''}"></i>`).join('')}</div></section>
    <div class="two sec">
      <section class="panel" aria-labelledby="th-p"><h2 id="th-p" style="font-size:16px;margin-bottom:12px">Chapters by theme</h2><div class="bars">${DOC.themes.map((t) => { const es = DOC.episodes.filter((e) => e.theme === t), tot = es.reduce((s, e) => s + e.chapters.length, 0), ww = es.reduce((s, e) => s + watched(e).length, 0), p = tot ? Math.round((100 * ww) / tot) : 0; return bar(t, `#/catalog?theme=${encodeURIComponent(t)}`, p, p + '%'); }).join('')}</div></section>
      <section class="panel" aria-labelledby="cm-p"><h2 id="cm-p" style="font-size:16px;margin-bottom:12px">Concept mastery</h2>${SRC.concepts === null ? '<p class="muted small">The concept library is not in this build yet, so mastery cannot be computed.</p>' : cm.some((x) => x.m.done) ? `<div class="bars">${cm.filter((x) => x.m.done).sort((a, b) => a.m.pct - b.m.pct).map(({ c, m }) => bar(c.name, `#/concept/${c.id}`, m.pct, m.pct + '%', m.pct < 60)).join('')}</div><p class="muted small">Red = below 60%: shown first and used for recommendations.</p>` : '<p class="muted small">Answer quiz or assessment questions linked to a concept to see your mastery.</p>'}</section>
    </div>
    <section class="sec" aria-labelledby="ip-h"><div class="sec-head"><h2 id="ip-h">In progress</h2></div>${star.length ? `<div class="panel bars">${star.map((e) => bar(`${e.id} ${e.title}`, `#/lesson/${e.id}`, lessonPct(e), lessonPct(e) + '%')).join('')}</div>` : emptyBox('Nothing in progress', 'Tick chapters or answer questions in any lesson.')}</section>
    <section class="sec" aria-labelledby="rc-h"><div class="sec-head"><h2 id="rc-h">Recommended next, and why</h2></div>${rec.length ? `<div class="panel"><ol class="timeline">${rec.map((r) => `<li><span class="k">${r.type}</span><span><a href="${r.type === 'lesson' ? '#/lesson/' + r.id : '#/assessment/' + r.id}">${r.type === 'lesson' ? r.id + ' · ' + esc(EP.get(r.id).title) : esc(AS.get(r.id).title)}</a><br><span class="muted small">${esc(r.why)}</span></span></li>`).join('')}</ol>
      <p class="muted small">Rules, in order: continue what you started · prerequisites of lessons in progress · concept gaps (&lt;60%) · next step of a started path · assessments after finished lessons · same theme as your last lesson · easiest full lesson packs.</p></div>` : emptyBox('No recommendations', 'No lesson packs in this build.')}</section>`;
  };

  /* ----- favourites / history ----- */
  function describe(key) {
    const [k, a, b] = key.split(':');
    if (k === 'lesson' && EP.has(a)) return { k: 'Lesson', href: `#/lesson/${a}`, t: `${a} · ${EP.get(a).title}` };
    if (k === 'drill' && EP.has(a) && EP.get(a).lesson && EP.get(a).lesson.drills[b - 1]) return { k: 'Drill', href: `#/drill/${a}/${b}`, t: `${EP.get(a).lesson.drills[b - 1].name} (${a})` };
    if (k === 'concept' && CON.has(a)) return { k: 'Concept', href: `#/concept/${a}`, t: CON.get(a).name };
    if (k === 'term' && GL.has(a)) return { k: 'Glossary', href: `#/glossary/${a}`, t: GL.get(a).term };
    if (k === 'path' && PA.has(a)) return { k: 'Path', href: `#/path/${a}`, t: PA.get(a).name };
    return null;
  }
  V.favourites = () => {
    const items = S.fav.map((k) => [k, describe(k)]).filter((x) => x[1]);
    const lessons = items.filter(([k]) => k.startsWith('lesson:')).map(([k]) => EP.get(k.split(':')[1]));
    const others = items.filter(([k]) => !k.startsWith('lesson:'));
    return `${head('My learning', 'Favourites', 'Save masterclasses, drills, concepts, glossary terms and paths with the heart button.')}
      ${!items.length ? emptyBox('No favourites yet', 'Tap the heart on a masterclass, drill, concept or term to save it here.', '<a class="btn" href="#/catalog">Browse masterclasses</a>') : ''}
      ${lessons.length ? `<section class="sec" style="margin-top:0"><h2 style="margin-bottom:12px">Masterclasses</h2><div class="grid">${lessons.map((e) => epCard(e)).join('')}</div></section>` : ''}
      ${others.length ? `<section class="sec"><h2 style="margin-bottom:12px">Saved items</h2><div class="panel"><ul class="timeline">${others.map(([k, d]) => `<li><span class="k">${d.k}</span><a href="${d.href}">${esc(d.t)}</a><span style="margin-left:auto">${favBtn(k, d.t)}</span></li>`).join('')}</ul></div></section>` : ''}`;
  };
  function describeHist(h) {
    if (h.k === 'drill') { const [a, b] = h.id.split('/'); return describe(`drill:${a}:${b}`); }
    if (h.k === 'assessment' && AS.has(h.id)) return { k: 'Assessment', href: `#/assessment/${h.id}`, t: AS.get(h.id).title };
    return describe(`${h.k}:${h.id}`);
  }
  V.history = () => {
    const items = S.history.map((h) => [h, describeHist(h)]).filter((x) => x[1]);
    return `${head('My learning', 'History', 'What you opened recently, newest first (last 200 visits).', items.length ? '<button class="btn quiet" type="button" data-clear-history>Clear history</button>' : '')}
      ${items.length ? `<div class="panel"><ol class="timeline">${items.map(([h, d]) => `<li><time datetime="${esc(h.t)}">${esc(new Date(h.t).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' }))}</time><span class="k">${d.k}</span><a href="${d.href}">${esc(d.t)}</a></li>`).join('')}</ol></div>`
      : emptyBox('No history yet', 'Lessons, drills, concepts, terms, paths and assessments you open appear here.', '<a class="btn" href="#/catalog">Browse masterclasses</a>')}`;
  };

  /* ----- settings ----- */
  V.settings = () => {
    const row = (name, file, n, extra = '') => `<tr><th scope="row">${name}</th><td><code>${esc(file)}</code></td><td>${n === null ? '<span class="chip warn">missing</span>' : `<span class="chip ok">${n}</span>`} ${extra}</td></tr>`;
    return `${head('My learning', 'Data & settings', 'Your progress stays in this browser under one versioned key. Nothing is sent anywhere.')}
    <div class="two">
      <section class="panel" aria-labelledby="ex-h"><h2 id="ex-h" style="font-size:16px;margin-bottom:8px">Export / import</h2>
        <p class="muted small">Storage key <code>${KEY}</code> · ${plural(S.history.length, 'history entry', 'history entries')} · ${plural(S.fav.length, 'favourite')}</p>
        <div class="btn-row"><button class="btn" type="button" data-export>Export progress (JSON)</button><label class="btn ghost" for="imp">Import JSON</label><input id="imp" type="file" accept="application/json,.json" class="sr"></div></section>
      <section class="panel" aria-labelledby="rs-h"><h2 id="rs-h" style="font-size:16px;margin-bottom:8px">Reset</h2>
        <p class="muted small">Deletes chapters watched, quiz answers, assessment attempts, favourites, history and streak from this browser.</p>
        <div id="reset-box"><button class="btn danger" type="button" data-reset>Reset all progress…</button></div></section>
    </div>
    <section class="sec panel" aria-labelledby="src-h"><h2 id="src-h" style="font-size:16px;margin-bottom:8px">Data in this build (${esc(DOC.built)})</h2>
      <div style="overflow-x:auto"><table class="small" style="width:100%;border-collapse:collapse;min-width:520px"><thead><tr><th scope="col" style="text-align:left">Source</th><th scope="col" style="text-align:left">File</th><th scope="col" style="text-align:left">Items</th></tr></thead><tbody>
      ${row('Masterclasses', 'docs/e2a-learn/E2A_LEARN_REGISTRY.json', DOC.episodes.length)}${row('Chapters', 'docs/e2a-learn/pilot-resources/chapters.json', SRC.chapters)}
      ${row('Lesson packs', 'docs/e2a-learn/pilot-resources/out/lessons.json', SRC.lessons)}${row('Glossary', CONTENT_DIR + 'glossary.json', SRC.glossary)}
      ${row('Concepts', CONTENT_DIR + 'concepts.json', SRC.concepts)}${row('Assessments', CONTENT_DIR + 'assessments.json', SRC.assessments)}
      ${row('Learning paths', CONTENT_DIR + 'paths.json', SRC.paths, SRC.paths_fallback ? `<span class="muted">(${DOC.paths.length} auto paths from lesson audiences)</span>` : '')}${row('Basketball IQ', 'interactive/learn-iq/scenarios.json', SRC.iq)}
      </tbody></table></div>
      <p class="muted small">All content is status REVIEW_REQUIRED (coach) unless stated. Masterclasses are unpublished and have no final owner approval. Masters are private and never embedded.</p></section>`;
  };

  /* ================= router ================= */
  let lastRoute = '';
  function parse() {
    const h = location.hash.replace(/^#\/?/, '') || 'home';
    const [path, query] = h.split('?');
    const parts = path.split('/').filter(Boolean).map(decodeURIComponent);
    return { view: parts[0] || 'home', args: parts.slice(1), qs: new URLSearchParams(query || '') };
  }
  const TITLES = { home: 'Home', catalog: 'Masterclasses', search: 'Search', lesson: 'Lesson', drills: 'Drills', drill: 'Drill', paths: 'Learning paths', path: 'Learning path', assessments: 'Assessments', assessment: 'Assessment', concepts: 'Concepts', concept: 'Concept', glossary: 'Glossary', iq: 'Basketball IQ', progress: 'Progress', favourites: 'Favourites', history: 'History', settings: 'Data & settings' };
  const NAV_OF = { lesson: 'catalog', drill: 'drills', path: 'paths', assessment: 'assessments', concept: 'concepts' };
  function render(keepScroll = false) {
    const r = parse();
    const fn = V[r.view] || (() => `${head('Not found', 'Page not found')}${emptyBox('This page does not exist', 'Use the menu to find your way.', '<a class="btn" href="#/home">Home</a>')}`);
    const y = window.scrollY;
    main.innerHTML = fn(r.args, r.qs);
    const navKey = NAV_OF[r.view] || r.view;
    $$('[data-nav]').forEach((a) => { if (a.dataset.nav === navKey) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
    const h1 = $('h1', main);
    document.title = `${h1 && r.view !== 'home' ? h1.textContent.trim() : TITLES[r.view] || 'E2A Learn'} · E2A Learn`;
    if (r.view === 'catalog') paintCatalog();
    if (r.view === 'search') paintSearch(r.qs.get('q') || '');
    if (r.view === 'drills') paintDrills();
    if (r.view === 'paths') paintPaths();
    if (r.view === 'concepts') paintConcepts();
    if (r.view === 'glossary') paintGlossary(r.args[0]);
    if (r.view === 'iq') paintIq();
    const route = location.hash;
    if (keepScroll) window.scrollTo(0, y);
    else if (route !== lastRoute) {
      if (!(r.view === 'glossary' && r.args[0]) && !(r.view === 'iq' && r.qs.get('focus')) && !r.qs.has('ch')) window.scrollTo(0, 0);
      if (r.qs.has('ch')) { const el = $('#ch-' + (+r.qs.get('ch'))); if (el) el.scrollIntoView({ block: 'center' }); }
      if (lastRoute && h1) h1.focus({ preventScroll: true });
      announce(`${document.title.replace(' · E2A Learn', '')} page`);
    }
    lastRoute = route;
    main.dataset.route = route;
    closeMenu();
  }
  window.addEventListener('hashchange', () => render());

  /* ================= events ================= */
  document.addEventListener('change', (ev) => {
    const t = ev.target;
    if (t.matches('[data-ch]')) {
      const e = EP.get(parse().args[0]); const i = +t.dataset.ch;
      const set = new Set(S.chapters[e.id] || []); t.checked ? set.add(i) : set.delete(i);
      S.chapters[e.id] = [...set].sort((a, b) => a - b); activity(); save();
      const p = lessonPct(e), ring = $('#ring'); ring.style.setProperty('--p', p); ring.setAttribute('aria-label', p + '% complete'); ring.firstElementChild.textContent = p + '%';
      $('#chcount').textContent = `${watched(e).length}/${e.chapters.length} watched`;
      announce(`${p}% complete`); return;
    }
    if (t.id && t.id.startsWith('f-')) { if (t.id === 'f-pack') F.pack = t.checked; else F[t.dataset.f] = t.value; paintCatalog(); return; }
    if (t.id && t.id.startsWith('d-') && t.tagName === 'SELECT') { DF[t.id.slice(2)] = t.value; paintDrills(); return; }
    if (t.id && t.id.startsWith('p-')) { PF[t.id.slice(2)] = t.value; paintPaths(); return; }
    if (t.id === 'c-level') { CF.level = t.value; paintConcepts(); return; }
    if (t.id && t.id.startsWith('i-')) { IF[t.id.slice(2)] = t.value; $('#iq-grid').dataset.focus = ''; paintIq(); return; }
    if (t.id === 'imp' && t.files[0]) {
      const fr = new FileReader();
      fr.onload = () => {
        try { const s = JSON.parse(fr.result); if (!s || s.v !== 2) throw new Error('not a v2 export'); S = normalize(s); save(); toast('Progress imported'); render(); }
        catch (e) { toast('Import failed: this is not an E2A Learn progress file'); }
      };
      fr.readAsText(t.files[0]);
    }
  });
  document.addEventListener('input', (ev) => {
    const t = ev.target;
    if (t.id === 'd-q') { DF.q = t.value; paintDrills(); }
    if (t.id === 'c-q') { CF.q = t.value; paintConcepts(); }
    if (t.id === 'g-q') { GQ = t.value; paintGlossary(); }
    if (t.id === 'q2') { history.replaceState(null, '', '#/search?q=' + encodeURIComponent(t.value)); lastRoute = location.hash; paintSearch(t.value); }
  });
  document.addEventListener('click', (ev) => {
    const t = ev.target.closest('button, a'); if (!t) return;
    if (t.matches('[data-fav]')) {
      const on = toggleFav(t.dataset.fav); t.setAttribute('aria-pressed', on);
      t.setAttribute('aria-label', t.getAttribute('aria-label').replace(/^(Add to|Remove from)/, on ? 'Remove from' : 'Add to'));
      toast(on ? 'Added to favourites' : 'Removed from favourites');
      if (parse().view === 'favourites') render(true);
      return;
    }
    if (t.matches('[data-opt]')) {
      const e = EP.get(parse().args[0]), box = t.closest('[data-q]'), i = +box.dataset.q;
      (S.quiz[e.id] ||= {})[i] = +t.dataset.opt; activity(); save();
      box.outerHTML = quizItem(e, e.lesson.quiz[i], i);
      const nb = $(`[data-q="${i}"] [data-opt="${t.dataset.opt}"]`); if (nb) nb.focus();
      const sc = quizScore(e); $('#quizscore').textContent = `${sc.done}/${e.lesson.quiz.length} answered · ${sc.right} correct`;
      const p = lessonPct(e), ring = $('#ring'); ring.style.setProperty('--p', p); ring.firstElementChild.textContent = p + '%'; ring.setAttribute('aria-label', p + '% complete');
      return;
    }
    if (t.matches('[data-tab]')) { selectTab(t.dataset.tab); return; }
    if (t.matches('[data-aopt]')) { RUN.answers[RUN.i] = +t.dataset.aopt; render(true); const b = $(`[data-aopt="${t.dataset.aopt}"]`); if (b) b.focus(); return; }
    if (t.matches('[data-anav]')) {
      const a = AS.get(RUN.id), d = +t.dataset.anav;
      if (d > 0 && RUN.i === a.items.length - 1) {
        const right = a.items.filter((it, k) => RUN.answers[k] === it.answer).length, score = right / a.items.length;
        const rec = (S.assess[a.id] ||= { attempts: [], best: null });
        const att = { t: new Date().toISOString(), right, total: a.items.length, score, answers: RUN.answers.slice() };
        rec.attempts.unshift(att); if (!rec.best || score > rec.best.score) rec.best = att;
        activity(); save(); RUN.done = true; location.hash = `#/assessment/${a.id}?do=result`; announce(`Score ${Math.round(score * 100)}%`); return;
      }
      RUN.i = Math.max(0, Math.min(a.items.length - 1, RUN.i + d)); render(); return;
    }
    if (t.matches('[data-retake]')) { RUN = null; return; }
    if (t.matches('[data-clear]') || t.id === 'f-clear') { Object.assign(F, { theme: '', level: '', position: '', age: '', dur: '', pack: false, sort: 'num' }); if (location.hash.includes('theme=')) location.hash = '#/catalog'; else render(); return; }
    if (t.matches('[data-kind]')) { searchKind = t.dataset.kind; paintSearch(parse().qs.get('q') || ''); const b = $(`[data-kind="${searchKind}"]`); if (b) b.focus(); return; }
    if (t.matches('[data-letter]')) { ev.preventDefault(); const el = $('#L-' + t.dataset.letter); if (el) { el.scrollIntoView({ block: 'start' }); } return; }
    if (t.matches('[data-clear-history]')) { S.history = []; save(); toast('History cleared'); render(); return; }
    if (t.matches('[data-export]')) {
      const blob = new Blob([JSON.stringify(S, null, 1)], { type: 'application/json' });
      const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = `e2a-learn-progress-${today()}.json`;
      document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500); toast('Progress exported'); return;
    }
    if (t.matches('[data-reset]')) {
      $('#reset-box').innerHTML = '<p role="alert"><b>Delete all progress in this browser?</b> This cannot be undone.</p><div class="btn-row"><button class="btn danger" type="button" data-reset-yes>Yes, reset everything</button><button class="btn quiet" type="button" data-reset-no>Cancel</button></div>';
      $('[data-reset-no]').focus(); return;
    }
    if (t.matches('[data-reset-yes]')) { S = fresh(); save(); try { localStorage.removeItem(OLD_KEY); } catch (e) { /* ignore */ } toast('Progress reset'); render(); return; }
    if (t.matches('[data-reset-no]')) { render(true); return; }
  });
  function selectTab(k) {
    $$('[role=tab]').forEach((b) => { const on = b.dataset.tab === k; b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1; });
    $$('[role=tabpanel]').forEach((p) => { p.hidden = p.id !== 'panel-' + k; });
    const r = parse(); r.qs.set('tab', k); r.qs.delete('ch');
    history.replaceState(null, '', `#/lesson/${r.args[0]}?${r.qs}`); lastRoute = location.hash;
  }
  document.addEventListener('keydown', (ev) => {
    const t = ev.target;
    if (t.matches('[role=tab]') && ['ArrowRight', 'ArrowLeft', 'Home', 'End'].includes(ev.key)) {
      const tabs = $$('[role=tab]'); let i = tabs.indexOf(t);
      i = ev.key === 'Home' ? 0 : ev.key === 'End' ? tabs.length - 1 : (i + (ev.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length;
      tabs[i].focus(); selectTab(tabs[i].dataset.tab); ev.preventDefault(); return;
    }
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName) || t.isContentEditable;
    if (!typing && (ev.key === '/' || ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === 'k'))) { ev.preventDefault(); $('#q').focus(); $('#q').select(); return; }
    if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === 'k') { ev.preventDefault(); $('#q').focus(); return; }
    if (ev.key === 'Escape' && $('#side').classList.contains('open')) { closeMenu(); $('#menuBtn').focus(); }
  });

  /* ----- header search (combobox) ----- */
  const qIn = $('#q'), qPanel = $('#qpanel'), qList = $('#qlist');
  let qSel = -1, qRes = [];
  function paintSuggest() {
    const q = qIn.value;
    if (!q.trim()) { qPanel.hidden = true; qIn.setAttribute('aria-expanded', 'false'); qIn.removeAttribute('aria-activedescendant'); return; }
    const all = search(q); qRes = all.slice(0, 8);
    qList.innerHTML = qRes.map((r, i) => `<li role="option" id="qo-${i}" aria-selected="${i === qSel}" data-href="${r.href}"><span class="k">${KIND_LABEL[r.kind]}</span><span><span class="t">${hl(r.title, q)}</span><span class="s">${hl(r.sub, q)}</span></span></li>`).join('')
      + `<li role="option" id="qo-all" class="all" aria-selected="${qSel === qRes.length}" data-href="#/search?q=${encodeURIComponent(q)}">${all.length ? `See all ${all.length} results` : 'No results · open search page'}</li>`;
    qPanel.hidden = false; qIn.setAttribute('aria-expanded', 'true');
    if (qSel >= 0) qIn.setAttribute('aria-activedescendant', qSel === qRes.length ? 'qo-all' : 'qo-' + qSel); else qIn.removeAttribute('aria-activedescendant');
    announce(`${all.length} results`);
  }
  function goSuggest(href) { qPanel.hidden = true; qIn.setAttribute('aria-expanded', 'false'); qIn.blur(); qSel = -1; location.hash = href; }
  qIn.addEventListener('input', () => { qSel = -1; paintSuggest(); });
  qIn.addEventListener('focus', () => { if (qIn.value.trim()) paintSuggest(); });
  qIn.addEventListener('keydown', (ev) => {
    const n = qRes.length + 1;
    if (ev.key === 'ArrowDown') { ev.preventDefault(); qSel = (qSel + 1) % n; paintSuggest(); }
    else if (ev.key === 'ArrowUp') { ev.preventDefault(); qSel = (qSel - 1 + n) % n; paintSuggest(); }
    else if (ev.key === 'Enter') { ev.preventDefault(); if (!qIn.value.trim()) return; goSuggest(qSel >= 0 && qSel < qRes.length ? qRes[qSel].href : `#/search?q=${encodeURIComponent(qIn.value)}`); }
    else if (ev.key === 'Escape') { qPanel.hidden = true; qIn.setAttribute('aria-expanded', 'false'); qSel = -1; }
  });
  qList.addEventListener('mousedown', (ev) => { const li = ev.target.closest('li[data-href]'); if (li) { ev.preventDefault(); goSuggest(li.dataset.href); } });
  document.addEventListener('mousedown', (ev) => { if (!ev.target.closest('.search-wrap')) { qPanel.hidden = true; qIn.setAttribute('aria-expanded', 'false'); } });

  /* ----- mobile menu ----- */
  const side = $('#side'), scrim = $('#scrim'), menuBtn = $('#menuBtn');
  function closeMenu() { side.classList.remove('open'); scrim.hidden = true; menuBtn.setAttribute('aria-expanded', 'false'); }
  menuBtn.addEventListener('click', () => {
    const open = !side.classList.contains('open');
    side.classList.toggle('open', open); scrim.hidden = !open; menuBtn.setAttribute('aria-expanded', String(open));
    if (open) $('a', side).focus();
  });
  scrim.addEventListener('click', closeMenu);

  // expose a tiny read-only hook for automated UI tests
  window.E2A_LEARN = { version: DOC.schema, key: KEY, state: () => JSON.parse(JSON.stringify(S)), recommendations, search: (q) => search(q).map((r) => ({ kind: r.kind, id: r.id, title: r.title })) };
  render();
})();
