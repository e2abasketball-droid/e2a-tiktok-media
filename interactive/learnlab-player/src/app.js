// E2A learnlab Playbook Player (7.3). Data: window.E2A_PLAYER_DATA (built by build.py). Drawing: window.E2ACourt.
// Test hook: window.__player (setTime / play / pause / setSpeed / toggle / select / loopMoment / compare / load / state).
// ?clock=manual stops the animation clock so a test can step time deterministically.
(function () {
  'use strict';
  const D = window.E2A_PLAYER_DATA, K = window.E2ACourt;
  const $ = (id) => document.getElementById(id);
  const manual = /[?&]clock=manual/.test(location.search);
  const cv = $('court'), ctx = cv.getContext('2d');
  const S = {g: 0, p: 0, t: 0, playing: false, speed: 1, arrows: true, graphics: true, trails: false, compare: false,
    sel: null, loop: null, cmpIdx: 0};
  const group = () => D.groups[S.g];
  const play = () => group().plays[S.p];

  // ---------------------------------------------------------------- sampling (linear between dump frames)
  function frameAt(pl, t) {
    const F = pl.frames, hz = D.hz;
    const i = Math.max(0, Math.min(F.length - 2, Math.floor(t * hz)));
    const a = F[i], b = F[i + 1], u = Math.max(0, Math.min(1, (t - a.t) / Math.max(1e-6, b.t - a.t)));
    const P = {};
    for (const k in a.P) P[k] = [a.P[k][0] + (b.P[k][0] - a.P[k][0]) * u, a.P[k][1] + (b.P[k][1] - a.P[k][1]) * u, a.P[k][2]];
    const B = a.B.map((x, j) => x + (b.B[j] - x) * u);
    return {t, P, B, h: u < 0.5 ? a.h : b.h, fl: u < 0.5 ? a.fl : b.fl};
  }
  function trail(pl, id, t0, t1) {
    const out = [], step = 1 / D.hz;
    for (let t = Math.max(0, t0); t <= Math.min(pl.duration, t1) + 1e-9; t += step) out.push(frameAt(pl, t).P[id]);
    return out;
  }

  // ---------------------------------------------------------------- draw
  function draw() {
    const pl = play(), v = K.view(cv), f = frameAt(pl, S.t);
    K.drawCourt(ctx, v);
    const team = Object.fromEntries(pl.players.map((p) => [p.id, p.team]));
    if (S.sel) K.path(ctx, v, trail(pl, S.sel, 0, pl.duration), 'rgba(201,162,77,0.35)', [4, 6]);
    if (S.trails) for (const id in f.P) K.path(ctx, v, trail(pl, id, S.t - 1.2, S.t), team[id] === 'O' ? 'rgba(201,162,77,0.55)' : 'rgba(255,255,255,0.4)');
    if (S.arrows) for (const id in f.P) {
      const fut = frameAt(pl, Math.min(pl.duration, S.t + 1.2)).P[id];
      const d = Math.hypot(fut[0] - f.P[id][0], fut[1] - f.P[id][1]);
      if (d > 0.8) K.arrow(ctx, v, f.P[id], fut, team[id] === 'O' ? K.C.gold : 'rgba(255,255,255,0.8)', [7, 6], Math.max(1.5, v.s * 0.05));
    }
    if (S.graphics) {
      for (const sc of pl.screens) if (S.t >= sc.from && S.t <= sc.to) K.screenBar(ctx, v, f.P[sc.player], f.P[sc.player][2]);
      for (const b of pl.ball) {
        if (b.type === 'pass' && S.t >= b.t0 - 0.9 && S.t <= b.t1) {
          K.arrow(ctx, v, frameAt(pl, b.t0).P[b.from], frameAt(pl, b.t1).P[b.to], K.C.white, S.t < b.t0 ? [3, 5] : null);
        } else if (b.type !== 'pass' && S.t >= b.t0 - 0.6 && S.t <= b.t1) {
          K.arrow(ctx, v, frameAt(pl, b.t0).P[b.player], [0, K.COURT.rimY + 0.3], K.C.white, [3, 5]);
        }
      }
    }
    for (const id in f.P) K.player(ctx, v, id, f.P[id], {halo: S.sel === id});
    K.ball(ctx, v, f.B);
    $('clock').textContent = `${S.t.toFixed(2)} s`;
    $('scrub').value = Math.round(1000 * S.t / pl.duration);
    explainAt();
  }

  // ---------------------------------------------------------------- panels
  function explainAt() {
    const pl = play();
    let cur = null;
    pl.moments.forEach((m, i) => { if (m.t <= S.t + 1e-6) cur = i; });
    [...$('moments').children].forEach((li, i) => li.classList.toggle('on', i === cur));
    const m = cur == null ? null : pl.moments[cur];
    const says = m && m.says.length ? m.says.join(' ') : '';
    $('explain').innerHTML = '';
    const h = document.createElement('div');
    h.textContent = m ? `${m.label} (${m.t.toFixed(2)} s)` : 'Start of the play';
    h.style.fontWeight = '700';
    const p = document.createElement('div');
    p.textContent = says || pl.notes.join(' ');
    if (!says) p.style.opacity = '0.8';
    $('explain').append(h, p);
    if (S.loop) { const l = document.createElement('div'); l.className = 'flag'; l.textContent = `Looping ${S.loop[0].toFixed(1)}-${S.loop[1].toFixed(1)} s`; $('explain').append(l); }
  }
  function renderPlayPanels() {
    const g = group(), pl = play();
    $('branches').innerHTML = '';
    g.plays.forEach((q, i) => {
      const b = document.createElement('button'); b.textContent = `Branch ${String.fromCharCode(65 + i)}`;
      b.title = q.title; b.className = i === S.p ? 'sel' : ''; b.addEventListener('click', () => api.load(S.g, i));
      $('branches').append(b);
    });
    $('meta').textContent = `${pl.title} · ${pl.id} · validator ${pl.validator.passed}/${pl.validator.passed + pl.validator.failed} PASS` +
      (g.e2al ? ` · E2A Learn ${g.e2al}` : '') + ` · branches fork at ${g.fork.toFixed(2)} s`;
    $('moments').innerHTML = '';
    pl.moments.forEach((m, i) => {
      const li = document.createElement('li');
      li.textContent = `${m.label} · ${m.t.toFixed(2)} s` + (m.says.length ? ' ✎' : '');
      li.addEventListener('click', () => { api.setTime(m.t); api.pause(); });
      const lp = document.createElement('button'); lp.className = 'lp'; lp.textContent = '⟳'; lp.title = 'Loop this moment';
      lp.addEventListener('click', (e) => { e.stopPropagation(); api.loopMoment(i); });
      li.append(lp); $('moments').append(li);
    });
    renderQuiz();
    renderSel();
  }
  function renderQuiz() {
    const pl = play(), box = $('quiz'); box.innerHTML = '';
    $('quizCard').style.display = pl.items.length ? '' : 'none';
    pl.items.forEach((it) => {
      const wrap = document.createElement('div');
      const go = document.createElement('button'); go.textContent = `Freeze at ${it.t.toFixed(2)} s (${it.level})`;
      go.addEventListener('click', () => { api.pause(); api.setTime(it.t); });
      const q = document.createElement('div'); q.textContent = it.prompt; q.style.margin = '6px 0';
      wrap.append(go, q);
      const fb = document.createElement('div'); fb.className = 'fb';
      it.options.forEach((o) => {
        const b = document.createElement('button'); b.className = 'opt'; b.textContent = `${o.id.toUpperCase()}. ${o.label}`;
        b.addEventListener('click', () => {
          b.classList.add(o.correct ? 'ok' : 'no'); fb.textContent = o.feedback + (o.correct ? ' ' + it.justification : '');
        });
        wrap.append(b);
      });
      if (it.status === 'COACH_REVIEW') { const f = document.createElement('div'); f.className = 'flag'; f.textContent = `Coach review: ${it.flags.join(', ')}`; wrap.append(f); }
      wrap.append(fb); box.append(wrap);
    });
  }
  function renderSel() {
    const pl = play();
    if (!S.sel) { $('sel').textContent = 'Tap a player on the court.'; return; }
    const p = pl.players.find((q) => q.id === S.sel);
    $('sel').textContent = `${p.id} · ${p.team === 'O' ? 'offence' : 'defence'} · ${p.role}` + (p.guards ? ` (guards ${p.guards})` : '');
  }

  // ---------------------------------------------------------------- clock
  let last = null;
  function tick(now) {
    if (S.playing && last != null) advance((now - last) / 1000 * S.speed);
    last = now; draw();
    if (!manual) requestAnimationFrame(tick);
  }
  function advance(dt) {
    const pl = play();
    S.t += dt;
    if (S.loop && S.t > S.loop[1]) S.t = S.loop[0];
    if (S.t >= pl.duration) {
      if (S.compare && group().plays.length > 1) {      // sequential compare: next branch, from just before the fork
        S.cmpIdx = (S.cmpIdx + 1) % group().plays.length; S.p = S.cmpIdx;
        S.t = Math.max(0, group().fork - 1.5); renderPlayPanels(); banner();
      } else { S.t = pl.duration; S.playing = false; $('btnPlay').textContent = 'Play'; }
    }
  }
  function banner() {
    $('banner').textContent = S.compare ? `Compare · Branch ${String.fromCharCode(65 + S.p)} of ${group().plays.length}: ${play().title}` : play().title;
  }

  // ---------------------------------------------------------------- API (UI + tests)
  const api = {
    load(g, p) { S.g = g; S.p = p || 0; S.cmpIdx = S.p; S.t = 0; S.loop = null; S.sel = null; $('btnLoopOff').disabled = true; renderPlayPanels(); banner(); draw(); },
    setTime(t) { S.t = Math.max(0, Math.min(play().duration, t)); draw(); },
    step(dt) { advance(dt); draw(); },
    play() { if (S.t >= play().duration - 1e-6 && !S.loop) S.t = 0; S.playing = true; $('btnPlay').textContent = 'Pause'; },
    pause() { S.playing = false; $('btnPlay').textContent = 'Play'; },
    setSpeed(x) { S.speed = x; $('speed').value = String(x); },
    toggle(name, on) { S[name] = on == null ? !S[name] : on; const m = {arrows: 'tgArrows', graphics: 'tgGraphics', trails: 'tgTrails', compare: 'tgCompare'}; if (m[name]) $(m[name]).checked = S[name]; if (name === 'compare') { S.cmpIdx = S.p; if (S.compare) S.loop = null; banner(); } draw(); },
    select(id) { S.sel = S.sel === id ? null : id; renderSel(); draw(); },
    loopMoment(i) { const m = play().moments[i]; S.loop = [Math.max(0, m.t - 1.2), Math.min(play().duration, m.t + 1.2)]; S.t = S.loop[0]; $('btnLoopOff').disabled = false; api.play(); draw(); },
    loopOff() { S.loop = null; $('btnLoopOff').disabled = true; draw(); },
    compare(on) { api.toggle('compare', on); },
    state() { return JSON.parse(JSON.stringify({g: S.g, p: S.p, t: S.t, playing: S.playing, speed: S.speed, arrows: S.arrows, graphics: S.graphics, trails: S.trails, compare: S.compare, sel: S.sel, loop: S.loop, play: play().id})); },
    data: D,
  };
  window.__player = api;

  // ---------------------------------------------------------------- wiring
  D.groups.forEach((g, i) => { const o = document.createElement('option'); o.value = i; o.textContent = g.name; $('group').append(o); });
  $('group').addEventListener('change', (e) => api.load(+e.target.value, 0));
  $('btnPlay').addEventListener('click', () => (S.playing ? api.pause() : api.play()));
  $('scrub').addEventListener('input', (e) => { api.pause(); api.setTime(play().duration * e.target.value / 1000); });
  $('speed').addEventListener('change', (e) => api.setSpeed(+e.target.value));
  $('tgArrows').addEventListener('change', (e) => api.toggle('arrows', e.target.checked));
  $('tgGraphics').addEventListener('change', (e) => api.toggle('graphics', e.target.checked));
  $('tgTrails').addEventListener('change', (e) => api.toggle('trails', e.target.checked));
  $('tgCompare').addEventListener('change', (e) => api.compare(e.target.checked));
  $('btnLoopOff').addEventListener('click', () => api.loopOff());
  cv.addEventListener('click', (e) => {
    const r = cv.getBoundingClientRect(), v = K.view(cv);
    const x = (e.clientX - r.left) * cv.width / r.width, y = (e.clientY - r.top) * cv.height / r.height;
    const f = frameAt(play(), S.t);
    let best = null, bd = 1e9;
    for (const id in f.P) { const d = Math.hypot(v.X(f.P[id][0]) - x, v.Y(f.P[id][1]) - y); if (d < bd) { bd = d; best = id; } }
    if (best && bd < v.s * 0.9) api.select(best);
  });
  document.addEventListener('keydown', (e) => {
    if (e.target.tagName === 'INPUT' && e.target.type === 'range') return;
    if (e.code === 'Space') { e.preventDefault(); S.playing ? api.pause() : api.play(); }
    if (e.key === 'ArrowRight') api.setTime(S.t + 1 / D.hz);
    if (e.key === 'ArrowLeft') api.setTime(S.t - 1 / D.hz);
  });
  api.load(0, 0);
  if (!manual) requestAnimationFrame(tick);
})();
